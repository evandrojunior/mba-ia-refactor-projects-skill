#!/usr/bin/env bash
# Verificação runtime do code-smells-project (PR #7 re-execução: exp<=agora;
# commit 3535e19: assinatura não-ASCII -> 401 em vez de 500).
# Ordem: rejeição (401) -> papel (403) -> happy path -> mutações -> público.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
APP="$ROOT/code-smells-project"
PY="$APP/.venv/bin/python"
FORGE="$HERE/forge_token.py"
PORT="${PORT:-5093}"
PORT_TTL="${PORT_TTL:-5097}"
SECRET="verify-secret-smells-20261215"
BASE="http://127.0.0.1:$PORT"
PASS=0; FAIL=0

check() {
  if [ "$2" = "$3" ]; then
    PASS=$((PASS+1)); printf 'PASS  %-72s %s\n' "$1" "status=$3"
  else
    FAIL=$((FAIL+1)); printf 'FAIL  %-72s esperado=%s obtido=%s %s\n' "$1" "$2" "$3" "${4:-}"
  fi
}
req() {
  local m="$1" u="$2"; shift 2
  CODE=$(curl -s -o "$HERE/.body.json" -w '%{http_code}' -X "$m" "$u" -H 'Content-Type: application/json' "$@")
  BODY=$(cat "$HERE/.body.json")
}
wait_boot() {
  local p="$1" u="$2" i
  for i in $(seq 1 80); do
    if curl -s -o /dev/null --max-time 1 "$u"; then return 0; fi
    sleep 0.25
  done
  echo "ERRO: servidor na porta $p não respondeu" >&2; return 1
}
port_free() { ! lsof -ti ":$1" >/dev/null 2>&1; }
start_server() { # db port ttl
  env PORT="$2" DB_PATH="$1" SECRET_KEY="$SECRET" TOKEN_TTL_SECONDS="$3" HOST=127.0.0.1 \
    "$PY" "$APP/app.py" > "$HERE/.server-$2.log" 2>&1 &
  SRV_PID=$!
  wait_boot "$2" "http://127.0.0.1:$2/health" || { cat "$HERE/.server-$2.log"; exit 1; }
}
stop_server() { kill "$SRV_PID" 2>/dev/null; wait "$SRV_PID" 2>/dev/null; sleep 0.3; }

echo "=== code-smells-project: verificação PR #7 + fix não-ASCII (token HMAC) ==="
port_free "$PORT" || { echo "porta $PORT ocupada"; exit 1; }
port_free "$PORT_TTL" || { echo "porta $PORT_TTL ocupada"; exit 1; }

DB="$HERE/smells-$$-main.db"; rm -f "$DB"
echo "--- Boot 1: banco novo (seed: Admin=admin@loja.com, João=cliente) ---"
start_server "$DB" "$PORT" 3600

# ---- 1. REJEIÇÃO (401) na rota guardada GET /usuarios ----
req GET "$BASE/usuarios"
check "sem header Authorization" 401 "$CODE"

req GET "$BASE/usuarios" -H "Authorization: Basic ZGV2X3VzZXI6eA=="
check "esquema Basic (não Bearer)" 401 "$CODE"

req GET "$BASE/usuarios" -H "Authorization: Bearer dev_admin_token"
check "token estático antigo dev_admin_token" 401 "$CODE"

req POST "$BASE/login" -d '{"email":"admin@loja.com","senha":"admin123"}'
LOGIN_CODE="$CODE"; ADMIN_TOKEN=$(printf '%s' "$BODY" | "$PY" -c 'import json,sys; print(json.load(sys.stdin)["dados"]["token"])')

TAMPERED=$(printf '%s' "$ADMIN_TOKEN" | sed 's/.$//')
LASTC=${ADMIN_TOKEN: -1}
if [ "$LASTC" = "A" ]; then TAMPERED="${TAMPERED}B"; else TAMPERED="${TAMPERED}A"; fi
req GET "$BASE/usuarios" -H "Authorization: Bearer $TAMPERED"
check "assinatura adulterada (1 caractere)" 401 "$CODE"

req GET "$BASE/usuarios" -H "Authorization: Bearer abc.é"
check "assinatura não-ASCII 'abc.é' (antes do fix 3535e19: 500)" 401 "$CODE"

WRONG=$("$PY" "$FORGE" "outro-segredo-xyz" 1 admin 300)
req GET "$BASE/usuarios" -H "Authorization: Bearer $WRONG"
check "assinado com OUTRO secret" 401 "$CODE"

EXPIRED=$("$PY" "$FORGE" "$SECRET" 1 admin -5)
req GET "$BASE/usuarios" -H "Authorization: Bearer $EXPIRED"
check "expira: exp = agora-5 (assinatura correta)" 401 "$CODE"

AT_NOW=$("$PY" "$FORGE" "$SECRET" 1 admin 0)
req GET "$BASE/usuarios" -H "Authorization: Bearer $AT_NOW"
check "limite: exp == agora -> rejeitado (exp <= agora)" 401 "$CODE"

req POST "$BASE/login" -d '{"email":"admin@loja.com","senha":"errada"}'
check "login senha errada -> 401" 401 "$CODE"

# ---- 2. PAPEL (403) ----
req POST "$BASE/login" -d '{"email":"joao@email.com","senha":"123456"}'
CLI_TOKEN=$(printf '%s' "$BODY" | "$PY" -c 'import json,sys; print(json.load(sys.stdin)["dados"]["token"])')
req GET "$BASE/usuarios" -H "Authorization: Bearer $CLI_TOKEN"
check "tipo=cliente em GET /usuarios (admin-only)" 403 "$CODE"

req POST "$BASE/admin/reset-db" -H "Authorization: Bearer $CLI_TOKEN" -d '{}'
check "tipo=cliente em POST /admin/reset-db (admin-only)" 403 "$CODE"

req GET "$BASE/usuarios/1" -H "Authorization: Bearer $CLI_TOKEN"
check "cliente vendo OUTRO usuário em GET /usuarios/<id>" 403 "$CODE"

# ---- 3. HAPPY PATH ----
check "login admin seed -> 200" 200 "$LOGIN_CODE"
CLAIMS=$(printf '%s' "$ADMIN_TOKEN" | "$PY" -c '
import base64, json, sys
body = sys.argv[1].split(".")[0]; body += "=" * (-len(body) % 4)
p = json.loads(base64.urlsafe_b64decode(body))
print(str(p["sub"]) + "|" + str(p["tipo"]) + "|" + str(p["exp"] - p["iat"]))' "$ADMIN_TOKEN")
check "claims do token: sub=1, tipo=admin, exp-iat=3600" "1|admin|3600" "$CLAIMS"

req GET "$BASE/usuarios" -H "Authorization: Bearer $ADMIN_TOKEN"
check "admin em GET /usuarios -> 200" 200 "$CODE"

req GET "$BASE/usuarios/2" -H "Authorization: Bearer $CLI_TOKEN"
check "cliente vendo a si próprio em GET /usuarios/<id> -> 200" 200 "$CODE"

FUT=$("$PY" "$FORGE" "$SECRET" 2 cliente 5)
req GET "$BASE/usuarios" -H "Authorization: Bearer $FUT"
check "limite: exp==agora+5 -> assinatura aceita (403 de papel, não 401)" 403 "$CODE"

# ---- 4. MUTAÇÕES ----
# reset_all() apaga TODAS as tabelas (inclusive usuarios) e o seed só roda no
# boot: após o reset, login deve dar 401 (usuários não existem mais).
req POST "$BASE/admin/reset-db" -H "Authorization: Bearer $ADMIN_TOKEN" -d '{}'
check "admin em POST /admin/reset-db -> 200" 200 "$CODE"

req POST "$BASE/login" -d '{"email":"admin@loja.com","senha":"admin123"}'
check "login após reset-db -> 401 (reset apaga usuários; seed só no boot)" 401 "$CODE"

req GET "$BASE/usuarios" -H "Authorization: Bearer $ADMIN_TOKEN"
check "token admin antigo após reset -> 200 lista vazia (claims do token; papel NÃO é recarregado do banco)" "200" "$CODE"

req GET "$BASE/usuarios"
check "GET /usuarios sem header após reset -> 401" 401 "$CODE"

# ---- 5. PÚBLICO / SEM REGRESSÃO ----
req GET "$BASE/"
check "GET / público -> 200" 200 "$CODE"
req GET "$BASE/produtos"
check "GET /produtos público -> 200" 200 "$CODE"
req GET "$BASE/health"
check "GET /health público -> 200" 200 "$CODE"
req GET "$BASE/usuarios"
check "rota guardada sem header pós-mutações -> 401" 401 "$CODE"

stop_server

echo "--- Boot 2: TOKEN_TTL_SECONDS=1 (expiração real em 1s) ---"
DB2="$HERE/smells-$$-ttl.db"; rm -f "$DB2"
start_server "$DB2" "$PORT_TTL" 1
BASE2="http://127.0.0.1:$PORT_TTL"

req POST "$BASE2/login" -d '{"email":"admin@loja.com","senha":"admin123"}'
check "login com TTL=1 -> 200" 200 "$CODE"
TTL_TOKEN=$(printf '%s' "$BODY" | "$PY" -c 'import json,sys; print(json.load(sys.stdin)["dados"]["token"])')
TTL_CLAIMS=$(printf '%s' "$TTL_TOKEN" | "$PY" -c '
import base64, json, sys
body = sys.argv[1].split(".")[0]; body += "=" * (-len(body) % 4)
p = json.loads(base64.urlsafe_b64decode(body))
print(p["exp"] - p["iat"])' "$TTL_TOKEN")
check "claim exp-iat == 1 (TTL do env respeitado)" "1" "$TTL_CLAIMS"

sleep 2.5
req GET "$BASE2/usuarios" -H "Authorization: Bearer $TTL_TOKEN"
check "token com TTL=1 após 2.5s -> 401 (expiração real)" 401 "$CODE"
stop_server

rm -f "$DB" "$DB2" "$HERE/.body.json"
echo ""
echo "=== RESULTADO code-smells-project: $PASS passaram, $FAIL falharam ==="
[ "$FAIL" -eq 0 ]