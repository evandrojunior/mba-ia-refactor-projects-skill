#!/usr/bin/env bash
# Verificação runtime do ecommerce-api-legacy (PR #7: token assinado HMAC).
# Ordem dos casos: rejeição (401) -> papel (403) -> happy path -> mutações -> público.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
APP="$ROOT/ecommerce-api-legacy"
PY="${PYTHON:-python3}"
FORGE="$HERE/forge_token.py"
PORT="${PORT:-5091}"
PORT_TTL="${PORT_TTL:-5095}"
SECRET="verify-secret-ecom-20261215"
BASE="http://127.0.0.1:$PORT"
PASS=0; FAIL=0

check() { # nome esperado obtido [detalhe]
  if [ "$2" = "$3" ]; then
    PASS=$((PASS+1)); printf 'PASS  %-72s %s\n' "$1" "status=$3"
  else
    FAIL=$((FAIL+1)); printf 'FAIL  %-72s esperado=%s obtido=%s %s\n' "$1" "$2" "$3" "${4:-}"
  fi
}
req() { # método url [curl-args...] -> CODE/BODY
  local m="$1" u="$2"; shift 2
  BODY_FILE="$HERE/.body.json"
  CODE=$(curl -s -o "$BODY_FILE" -w '%{http_code}' -X "$m" "$u" "$@")
  BODY=$(cat "$BODY_FILE")
}
wait_boot() { # porta url-de-liveness (qualquer resposta HTTP = bind confirmado)
  local p="$1" u="$2" i
  for i in $(seq 1 60); do
    if curl -s -o /dev/null --max-time 1 "$u"; then return 0; fi
    sleep 0.25
  done
  echo "ERRO: servidor na porta $p não respondeu" >&2
  return 1
}
port_free() { ! lsof -ti ":$1" >/dev/null 2>&1; }

start_server() { # db secret port ttl [env extras...]
  local db="$1" secret="$2" port="$3" ttl="$4"; shift 4
  env PORT="$port" DB_PATH="$db" SECRET_KEY="$secret" TOKEN_TTL_SECONDS="$ttl" "$@" \
    node "$APP/src/app.js" > "$HERE/.server-$port.log" 2>&1 &
  SRV_PID=$!
  wait_boot "$port" "http://127.0.0.1:$port/" || { echo "boot falhou"; cat "$HERE/.server-$port.log"; exit 1; }
}
stop_server() {
  kill "$SRV_PID" 2>/dev/null; wait "$SRV_PID" 2>/dev/null
  sleep 0.3
}

echo "=== ecommerce-api-legacy: verificação PR #7 (token assinado HMAC) ==="
port_free "$PORT" || { echo "porta $PORT ocupada"; exit 1; }
port_free "$PORT_TTL" || { echo "porta $PORT_TTL ocupada"; exit 1; }

DB="$HERE/ecom-$$-main.db"
rm -f "$DB"

echo "--- Boot 1: banco novo, SECRET_KEY fixa, TTL padrão (3600) ---"
start_server "$DB" "$SECRET" "$PORT" 3600 env

# ---- 1. REJEIÇÃO (401) na rota guardada GET /api/admin/financial-report ----
req GET "$BASE/api/admin/financial-report"
check "sem header Authorization" 401 "$CODE"

req GET "$BASE/api/admin/financial-report" -H "Authorization: Basic ZGV2X3VzZXI6eA=="
check "esquema Basic (não Bearer)" 401 "$CODE"

req GET "$BASE/api/admin/financial-report" -H "Authorization: Bearer dev_admin_token"
check "token estático antigo dev_admin_token" 401 "$CODE"

req POST "$BASE/api/login" -H 'Content-Type: application/json' \
  -d '{"email":"leonan@fullcycle.com.br","password":"123"}'
LOGIN_CODE="$CODE"; ADMIN_TOKEN=$(printf '%s' "$BODY" | node -e 'let s="";process.stdin.on("data",d=>s+=d).on("end",()=>console.log(JSON.parse(s).token))')

# token adulterado: troca o último caractere da assinatura
TAMPERED=$(printf '%s' "$ADMIN_TOKEN" | sed 's/.$//' )
LASTC=${ADMIN_TOKEN: -1}
if [ "$LASTC" = "A" ]; then TAMPERED="${TAMPERED}B"; else TAMPERED="${TAMPERED}A"; fi
req GET "$BASE/api/admin/financial-report" -H "Authorization: Bearer $TAMPERED"
check "assinatura adulterada (1 caractere)" 401 "$CODE"

req GET "$BASE/api/admin/financial-report" -H "Authorization: Bearer abc.é"
check "assinatura não-ASCII 'abc.é' (antes do fix: 500)" 401 "$CODE"

WRONG=$("$PY" "$FORGE" "outro-segredo-xyz" 1 admin 300 b64url)
req GET "$BASE/api/admin/financial-report" -H "Authorization: Bearer $WRONG"
check "assinado com OUTRO secret" 401 "$CODE"

EXPIRED=$("$PY" "$FORGE" "$SECRET" 1 admin -5 b64url)
req GET "$BASE/api/admin/financial-report" -H "Authorization: Bearer $EXPIRED"
check "exp irado (agora-5, assinatura correta)" 401 "$CODE"

AT_NOW=$("$PY" "$FORGE" "$SECRET" 1 admin 0 b64url)
req GET "$BASE/api/admin/financial-report" -H "Authorization: Bearer $AT_NOW"
check "limite: exp == agora (deve ser rejeitado, exp<=agora)" 401 "$CODE"

req POST "$BASE/api/login" -H 'Content-Type: application/json' -d '{"email":"leonan@fullcycle.com.br","password":"errada"}'
check "login senha errada" 401 "$CODE"

# ---- 2. PAPEL (403): token válido mas role != admin ----
USER_TOK=$("$PY" "$FORGE" "$SECRET" 2 user 300 b64url)
req GET "$BASE/api/admin/financial-report" -H "Authorization: Bearer $USER_TOK"
check "role=user em rota admin (GET financial-report)" 403 "$CODE"

req DELETE "$BASE/api/users/1" -H "Authorization: Bearer $USER_TOK"
check "role=user em rota admin (DELETE /api/users/1)" 403 "$CODE"

FUT=$("$PY" "$FORGE" "$SECRET" 2 user 5 b64url)
req GET "$BASE/api/admin/financial-report" -H "Authorization: Bearer $FUT"
check "limite: exp==agora+5 com role=user -> assinatura aceita, 403 (não 401)" 403 "$CODE"

# ---- 3. HAPPY PATH ----
check "login admin seed -> 200" 200 "$LOGIN_CODE"
CLAIMS=$(printf '%s' "$ADMIN_TOKEN" | node -e 'let s="";process.stdin.on("data",d=>s+=d).on("end",()=>{const p=JSON.parse(Buffer.from(s.trim().split(".")[0],"base64url").toString());console.log(`${p.sub}|${p.role}|${p.exp-p.iat}`)})')
check "claims do token: sub=1, role=admin, exp-iat=3600" "1|admin|3600" "$CLAIMS"

req GET "$BASE/api/admin/financial-report" -H "Authorization: Bearer $ADMIN_TOKEN"
check "admin válido em rota guardada -> 200" 200 "$CODE"

req DELETE "$BASE/api/users/999" -H "Authorization: Bearer $ADMIN_TOKEN"
check "admin válido em usuário inexistente -> 404 (guarda passou)" 404 "$CODE"

# ---- 4. MUTAÇÕES ----
req DELETE "$BASE/api/users/1" -H "Authorization: Bearer $ADMIN_TOKEN"
check "admin válido em DELETE /api/users/1 -> 200 (cascade)" 200 "$CODE"

# ---- 5. PÚBLICO / SEM REGRESSÃO ----
req GET "$BASE/api/admin/financial-report"
check "rota guardada SEM header continua 401 (pós-mutações)" 401 "$CODE"

req POST "$BASE/api/checkout" -H 'Content-Type: application/json' \
  -d '{"usr":"Cliente Novo","eml":"novo@email.com","pwd":"abcd","c_id":1,"card":"4111111111111111"}'
check "checkout público sem regressão -> 200" 200 "$CODE"

req GET "$BASE/inexistente"
check "rota inexistente -> 404 (errorHandler ok)" 404 "$CODE"

stop_server

echo "--- Boot 2: ADMIN_NAME/EMAIL/PASSWORD via env (override do admin demo) ---"
DB2="$HERE/ecom-$$-override.db"
rm -f "$DB2"
start_server "$DB2" "$SECRET" "$PORT" 3600 env \
  ADMIN_NAME="Teste Admin" ADMIN_EMAIL="teste@loja.com" ADMIN_PASSWORD="Teste@123"

req POST "$BASE/api/login" -H 'Content-Type: application/json' \
  -d '{"email":"leonan@fullcycle.com.br","password":"123"}'
check "credencial demo rejeitada com override ativo" 401 "$CODE"

req POST "$BASE/api/login" -H 'Content-Type: application/json' \
  -d '{"email":"teste@loja.com","password":"Teste@123"}'
check "nova credencial do env emite token -> 200" 200 "$CODE"
OV_TOKEN=$(printf '%s' "$BODY" | node -e 'let s="";process.stdin.on("data",d=>s+=d).on("end",()=>console.log(JSON.parse(s).token))')
OV_ROLE=$(printf '%s' "$OV_TOKEN" | node -e 'let s="";process.stdin.on("data",d=>s+=d).on("end",()=>{const p=JSON.parse(Buffer.from(s.trim().split(".")[0],"base64url").toString());console.log(p.role)})')
check "token emitido tem role=admin" "admin" "$OV_ROLE"
req GET "$BASE/api/admin/financial-report" -H "Authorization: Bearer $OV_TOKEN"
check "novo admin em rota guardada -> 200" 200 "$CODE"
stop_server

echo "--- Boot 3: banco LEGADO (users sem coluna role) -> migração ALTER TABLE ---"
DB3="$HERE/ecom-$$-legacy.db"
rm -f "$DB3"
( cd "$APP" && node -e '
const sqlite3 = require("sqlite3").verbose();
const authService = require("./src/services/authService");
const db = new sqlite3.Database(process.argv[1]);
db.serialize(() => {
  db.run("PRAGMA foreign_keys = ON");
  db.run("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE, pass TEXT NOT NULL)");
  db.run("INSERT INTO users (name, email, pass) VALUES (?, ?, ?)", ["Usuário Legado", "legado@email.com", authService.hashPassword("123")], function (err) {
    if (err) { console.error("insert falhou:", err.message); process.exit(1); }
    console.log("legacy db ok, id=" + this.lastID);
  });
});
' "$DB3" )
sleep 0.5
start_server "$DB3" "$SECRET" "$PORT" 3600 env

req POST "$BASE/api/login" -H 'Content-Type: application/json' \
  -d '{"email":"legado@email.com","password":"123"}'
check "usuário do banco legado loga após migração -> 200" 200 "$CODE"
LEG_ROLE=$(printf '%s' "$BODY" | node -e 'let s="";process.stdin.on("data",d=>s+=d).on("end",()=>console.log(JSON.parse(s).user.role))')
check "usuário legado migra como 'user' (sem promoção automática)" "user" "$LEG_ROLE"
LEG_TOKEN=$(printf '%s' "$BODY" | node -e 'let s="";process.stdin.on("data",d=>s+=d).on("end",()=>console.log(JSON.parse(s).token))')
req GET "$BASE/api/admin/financial-report" -H "Authorization: Bearer $LEG_TOKEN"
check "usuário legado em rota admin -> 403" 403 "$CODE"
stop_server

rm -f "$DB" "$DB2" "$DB3" "$HERE/.body.json"
echo ""
echo "=== RESULTADO ecommerce-api-legacy: $PASS passaram, $FAIL falharam ==="
[ "$FAIL" -eq 0 ]