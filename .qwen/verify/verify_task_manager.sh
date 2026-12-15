#!/usr/bin/env bash
# Verificação runtime do task-manager-api (PR #8: token assinado com identidade,
# papel e expiração; PR #6: guarda do último admin; fix não-ASCII do 3535e19).
# Ordem: rejeição (401) -> papel (403) -> happy path -> mutações -> público.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
APP="$ROOT/task-manager-api"
PY="$HERE/venv-tasks/bin/python"
FORGE="$HERE/forge_token.py"
PORT="${PORT:-5092}"
PORT_TTL="${PORT_TTL:-5096}"
SECRET="verify-secret-tasks-20261215"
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
jget() { printf '%s' "$BODY" | "$PY" -c 'import json,sys; d=json.load(sys.stdin); print(eval("d" + sys.argv[1]))' "$1" 2>/dev/null || printf 'PARSE_ERR'; }
jget_expr() { printf '%s' "$BODY" | "$PY" -c "$1" 2>/dev/null || printf 'PARSE_ERR'; }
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
run_seed() { # db ttl
  env DB_PATH="$1" SECRET_KEY="$SECRET" TOKEN_TTL_SECONDS="$2" "$PY" "$APP/seed.py" > /dev/null 2>&1
}
stop_server() { kill "$SRV_PID" 2>/dev/null; wait "$SRV_PID" 2>/dev/null; sleep 0.3; }

echo "=== task-manager-api: verificação PR #8 + #6 (token assinado, guarda último admin) ==="
port_free "$PORT" || { echo "porta $PORT ocupada"; exit 1; }
port_free "$PORT_TTL" || { echo "porta $PORT_TTL ocupada"; exit 1; }

DB="$HERE/tasks-$$-main.db"; rm -f "$DB"
run_seed "$DB" 3600
echo "--- Boot 1: banco novo (seed: joao=admin, maria=user, pedro=manager) ---"
start_server "$DB" "$PORT" 3600

# ---- 1. REJEIÇÃO (401) na rota guardada POST /users ----
req POST "$BASE/users" -d '{}'
check "sem header Authorization" 401 "$CODE"

req POST "$BASE/users" -H "Authorization: Basic ZGV2X3VzZXI6eA==" -d '{}'
check "esquema Basic (não Bearer)" 401 "$CODE"

req POST "$BASE/users" -H "Authorization: Bearer dev_admin_token" -d '{}'
check "token estático antigo dev_admin_token" 401 "$CODE"

req POST "$BASE/login" -d '{"email":"joao@email.com","password":"1234"}'
LOGIN_CODE="$CODE"; ADMIN_TOKEN=$(jget "['token']")

TAMPERED=$(printf '%s' "$ADMIN_TOKEN" | sed 's/.$//')
LASTC=${ADMIN_TOKEN: -1}
if [ "$LASTC" = "A" ]; then TAMPERED="${TAMPERED}B"; else TAMPERED="${TAMPERED}A"; fi
req POST "$BASE/users" -H "Authorization: Bearer $TAMPERED" -d '{}'
check "assinatura adulterada (1 caractere)" 401 "$CODE"

req POST "$BASE/users" -H "Authorization: Bearer abc.é" -d '{}'
check "assinatura não-ASCII 'abc.é' (antes do fix 3535e19: 500)" 401 "$CODE"

WRONG=$("$PY" "$FORGE" "outro-segredo-xyz" 1 admin 300)
req POST "$BASE/users" -H "Authorization: Bearer $WRONG" -d '{}'
check "assinado com OUTRO secret" 401 "$CODE"

EXPIRED=$("$PY" "$FORGE" "$SECRET" 1 admin -5)
req POST "$BASE/users" -H "Authorization: Bearer $EXPIRED" -d '{}'
check "expira: exp = agora-5 (assinatura correta)" 401 "$CODE"

AT_NOW=$("$PY" "$FORGE" "$SECRET" 1 admin 0)
req POST "$BASE/users" -H "Authorization: Bearer $AT_NOW" -d '{}'
check "limite: exp == agora -> rejeitado (exp <= agora)" 401 "$CODE"

# formato LEGADO `user_id:hmac(user_id)` — assinatura correta do esquema antigo
LEGACYcolon=$("$PY" -c "import hashlib, hmac; print('1:' + hmac.new('$SECRET'.encode(), b'1', hashlib.sha256).hexdigest())")
req POST "$BASE/users" -H "Authorization: Bearer $LEGACYcolon" -d '{}'
check "formato legado '1:<hmac>' (esquema antigo)" 401 "$CODE"

LEGACYdot=$(printf '%s' "$LEGACYcolon" | tr ':' '.')
req POST "$BASE/users" -H "Authorization: Bearer $LEGACYdot" -d '{}'
check "formato legado '1.<hmac>' (ponto no lugar de dois-pontos)" 401 "$CODE"

req POST "$BASE/login" -d '{"email":"joao@email.com","password":"errada"}'
check "login senha errada" 401 "$CODE"

# ---- 2. PAPEL (403) ----
req POST "$BASE/login" -d '{"email":"pedro@email.com","password":"pass"}'
MGR_TOKEN=$(jget "['token']")
req POST "$BASE/users" -H "Authorization: Bearer $MGR_TOKEN" -d '{"name":"X","email":"x@x.com","password":"abcd"}'
check "manager em POST /users" 403 "$CODE"

req PUT "$BASE/users/2" -H "Authorization: Bearer $MGR_TOKEN" -d '{"name":"X"}'
check "manager em PUT /users/<id>" 403 "$CODE"

req DELETE "$BASE/users/2" -H "Authorization: Bearer $MGR_TOKEN" -d '{}'
check "manager em DELETE /users/<id>" 403 "$CODE"

req PUT "$BASE/categories/1" -H "Authorization: Bearer $MGR_TOKEN" -d '{"name":"X"}'
check "manager em PUT /categories/<id>" 403 "$CODE"

req DELETE "$BASE/categories/1" -H "Authorization: Bearer $MGR_TOKEN" -d '{}'
check "manager em DELETE /categories/<id>" 403 "$CODE"

req POST "$BASE/login" -d '{"email":"maria@email.com","password":"abcd"}'
USR_TOKEN=$(jget "['token']")
req POST "$BASE/users" -H "Authorization: Bearer $USR_TOKEN" -d '{"name":"X","email":"x@x.com","password":"abcd"}'
check "user em POST /users" 403 "$CODE"

# ---- 3. HAPPY PATH ----
check "login admin seed -> 200" 200 "$LOGIN_CODE"
CLAIMS=$(printf '%s' "$ADMIN_TOKEN" | "$PY" -c '
import base64, json, sys
body = sys.argv[1].split(".")[0]
body += "=" * (-len(body) % 4)
p = json.loads(base64.urlsafe_b64decode(body))
print(str(p["sub"]) + "|" + str(p["role"]) + "|" + str(p["exp"] - p["iat"]))' "$ADMIN_TOKEN")
check "claims do token: sub=1, role=admin, exp-iat=3600" "1|admin|3600" "$CLAIMS"

req GET "$BASE/health"
check "GET /health público -> 200" 200 "$CODE"
req GET "$BASE/users"
check "GET /users público -> 200" 200 "$CODE"
req GET "$BASE/tasks"
check "GET /tasks público -> 200" 200 "$CODE"
req GET "$BASE/categories"
check "GET /categories público -> 200" 200 "$CODE"
req GET "$BASE/reports/summary"
check "GET /reports/summary público -> 200" 200 "$CODE"

# ---- 4. MUTAÇÕES ----
# 4a. Guarda do último admin ativo (PR #6): rejeições 409 ANTES de qualquer mutação
req PUT "$BASE/users/1" -H "Authorization: Bearer $ADMIN_TOKEN" -d '{"role":"user"}'
check "rebaixar o último admin -> 409" 409 "$CODE"
req PUT "$BASE/users/1" -H "Authorization: Bearer $ADMIN_TOKEN" -d '{"active":false}'
check "desativar o último admin -> 409" 409 "$CODE"
req DELETE "$BASE/users/1" -H "Authorization: Bearer $ADMIN_TOKEN" -d '{}'
check "deletar o último admin -> 409" 409 "$CODE"

# 4b. Admin happy path: criar usuário, promover, usar o token antigo
req POST "$BASE/users" -H "Authorization: Bearer $ADMIN_TOKEN" \
  -d '{"name":"Promovido","email":"promo@email.com","password":"abcd","role":"user"}'
check "admin em POST /users -> 201" 201 "$CODE"
PROMO_ID=$(jget "['id']")

req POST "$BASE/login" -d '{"email":"promo@email.com","password":"abcd"}'
PROMO_TOKEN=$(jget "['token']")

req PUT "$BASE/users/$PROMO_ID" -H "Authorization: Bearer $ADMIN_TOKEN" -d '{"role":"admin"}'
check "admin promove usuário a admin -> 200" 200 "$CODE"

req PUT "$BASE/categories/1" -H "Authorization: Bearer $PROMO_TOKEN" -d '{"name":"Backend"}'
check "token antigo (role=user) após promoção -> papel lido do banco, 200" 200 "$CODE"

req PUT "$BASE/users/$PROMO_ID" -H "Authorization: Bearer $ADMIN_TOKEN" -d '{"role":"user"}'
check "admin rebaixa o promovido -> 200" 200 "$CODE"

req PUT "$BASE/categories/1" -H "Authorization: Bearer $PROMO_TOKEN" -d '{"name":"Backend"}'
check "token antigo após rebaixamento -> 403 (papel do banco, não do token)" 403 "$CODE"

# 4c. Desativação invalida o token na hora
req POST "$BASE/users" -H "Authorization: Bearer $ADMIN_TOKEN" \
  -d '{"name":"Desativar","email":"desativar@email.com","password":"abcd","role":"user"}'
DES_ID=$(jget "['id']")
req POST "$BASE/login" -d '{"email":"desativar@email.com","password":"abcd"}'
DES_TOKEN=$(jget "['token']")
req PUT "$BASE/users/$DES_ID" -H "Authorization: Bearer $ADMIN_TOKEN" -d '{"active":false}'
check "admin desativa usuário -> 200" 200 "$CODE"
req POST "$BASE/users" -H "Authorization: Bearer $DES_TOKEN" -d '{"name":"X","email":"x2@x.com","password":"abcd"}'
check "token de usuário DESATIVADO -> 403 (recarregado do banco)" 403 "$CODE"
req POST "$BASE/login" -d '{"email":"desativar@email.com","password":"abcd"}'
check "login de usuário desativado -> 403" 403 "$CODE"

# 4d. Categorias: criar (público), atualizar e deletar (admin)
req POST "$BASE/categories" -d '{"name":"CatTeste","description":"desc","color":"#123456"}'
check "POST /categories (público) -> 201" 201 "$CODE"
CAT_ID=$(jget "['id']")
req PUT "$BASE/categories/$CAT_ID" -H "Authorization: Bearer $ADMIN_TOKEN" -d '{"name":"CatTeste2"}'
check "admin em PUT /categories/<id> -> 200" 200 "$CODE"
req DELETE "$BASE/categories/$CAT_ID" -H "Authorization: Bearer $ADMIN_TOKEN" -d '{}'
check "admin em DELETE /categories/<id> -> 200" 200 "$CODE"

# 4e. Limpeza: deletar usuários promocionados/desativados
req DELETE "$BASE/users/$PROMO_ID" -H "Authorization: Bearer $ADMIN_TOKEN" -d '{}'
check "admin deleta usuário não-admin -> 200" 200 "$CODE"
req DELETE "$BASE/users/$DES_ID" -H "Authorization: Bearer $ADMIN_TOKEN" -d '{}'
check "admin deleta usuário desativado -> 200" 200 "$CODE"

# 4f. Último admin de novo:DELETE /users/1 ainda bloqueado
req DELETE "$BASE/users/1" -H "Authorization: Bearer $ADMIN_TOKEN" -d '{}'
check "deletar o último admin (pós-limpeza) -> 409 de novo" 409 "$CODE"

# ---- 5. PÚBLICO / SEM REGRESSÃO ----
req GET "$BASE/users"
check "GET /users segue público pós-mutações -> 200" 200 "$CODE"
req POST "$BASE/users" -d '{}'
check "rota guardada sem header pós-mutações -> 401" 401 "$CODE"

stop_server

echo "--- Boot 2: TOKEN_TTL_SECONDS=3 (expiração real; margem evita corrida do harness) ---"
DB2="$HERE/tasks-$$-ttl.db"; rm -f "$DB2"
run_seed "$DB2" 3
start_server "$DB2" "$PORT_TTL" 3
BASE2="http://127.0.0.1:$PORT_TTL"

req POST "$BASE2/login" -d '{"email":"joao@email.com","password":"1234"}'
check "login com TTL=3 -> 200" 200 "$CODE"
TTL_TOKEN=$(jget "['token']")
TTL_CLAIMS=$(printf '%s' "$TTL_TOKEN" | "$PY" -c '
import base64, json, sys
body = sys.argv[1].split(".")[0]; body += "=" * (-len(body) % 4)
p = json.loads(base64.urlsafe_b64decode(body))
print(p["exp"] - p["iat"])' "$TTL_TOKEN")
check "claim exp-iat == 3 (TTL do env respeitado)" "3" "$TTL_CLAIMS"

req POST "$BASE2/users" -H "Authorization: Bearer $TTL_TOKEN" -d '{}'
check "token ainda válido passa a guarda (corpo vazio -> 400 validação)" 400 "$CODE"

sleep 4.5
req POST "$BASE2/users" -H "Authorization: Bearer $TTL_TOKEN" \
  -d '{"name":"Ttl","email":"ttl@email.com","password":"abcd"}'
check "token com TTL=3 após 4.5s -> 401 (expiração real)" 401 "$CODE"
stop_server

rm -f "$DB" "$DB2" "$HERE/.body.json"
echo ""
echo "=== RESULTADO task-manager-api: $PASS passaram, $FAIL falharam ==="
[ "$FAIL" -eq 0 ]