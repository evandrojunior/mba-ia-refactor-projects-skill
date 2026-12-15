# Validação em runtime — tokens assinados e auth (PRs #7 e #8)

**Data:** 2026-12-15 (execução) · **Branch:** `fix/signed-token-hardening` · **HEAD:** `3535e19`
**Escopo:** comprovar, com evidências de execução real das três aplicações, que os ajustes dos PRs #7 e #8 funcionam conforme documentado.

| Commit | PR | O que mudou |
|---|---|---|
| `c6d2f1a` | #7 (mergeado em `origin/main`) | Token estático → token HMAC-SHA256 assinado (`sub`/`role`/`iat`/`exp`) no `ecommerce-api-legacy`; migração da coluna `role`; admin bootstrap configurável via env; rejeição quando `agora == exp` (também no `code-smells-project`) |
| `7f40b6f` | #8 | Token assinado com identidade, papel e expiração no `task-manager-api` (antes `user_id:hmac`, sem `exp`, válido para sempre); papel autorizado a partir do **banco**, nunca do claim |
| `3535e19` | #8 (hardening) | Comparar bytes no `compare_digest` — assinatura não-ASCII passa a 401 em vez de 500 (`task-manager-api` e `code-smells-project`) |
| `749d83c` | #6 | Guarda do último administrador ativo (409) — testada junto porque interage com `DELETE /users` no task-manager-api |

## Resultado geral

| Aplicação | Stack | Checks | Resultado |
|---|---|---|---|
| `ecommerce-api-legacy` | Node/Express | **27/27** | ✅ PASS |
| `task-manager-api` | Flask | **47/47** | ✅ PASS |
| `code-smells-project` | Flask | **28/28** | ✅ PASS |
| **Total** | | **102/102** | ✅ |

Cada aplicação foi **subida de verdade** (processo Node/Flask real), com banco SQLite novo por boot, `SECRET_KEY` fixa de teste e portas dedicadas (5091–5097). Os casos foram executados na ordem rejeição (401) → papel não autorizado (403) → happy path → mutações → público/não-regressão, para que nenhum caso contamine o outro. Tokens adversariais (adulterados, de outro secret, expirados, de formato legado, não-ASCII) foram forjados com o mesmo algoritmo HMAC-SHA256 dos apps.

---

## 1. ecommerce-api-legacy (PR #7) — 27/27

### Boot 1 — banco novo, `SECRET_KEY` fixa, TTL padrão 3600

| # | Caso | Rota | Esperado | Obtido |
|---|---|---|---|---|
| 1 | Sem header `Authorization` | `GET /api/admin/financial-report` | 401 | ✅ 401 |
| 2 | Esquema `Basic` (não Bearer) | idem | 401 | ✅ 401 |
| 3 | Token estático antigo `dev_admin_token` | idem | 401 | ✅ 401 |
| 4 | Assinatura adulterada (1 caractere) | idem | 401 | ✅ 401 |
| 5 | Assinatura não-ASCII `abc.é` | idem | 401 (não 500) | ✅ 401 |
| 6 | Assinado com OUTRO secret | idem | 401 | ✅ 401 |
| 7 | Expirado (`exp = agora-5`, assinatura correta) | idem | 401 | ✅ 401 |
| 8 | Limite: `exp == agora` (rejeita, `exp <= agora`) | idem | 401 | ✅ 401 |
| 9 | Login senha errada | `POST /api/login` | 401 | ✅ 401 |
| 10 | `role=user` em rota admin (GET report) | `GET /api/admin/financial-report` | 403 | ✅ 403 |
| 11 | `role=user` em rota admin (DELETE user) | `DELETE /api/users/1` | 403 | ✅ 403 |
| 12 | Limite: `exp = agora+5` → assinatura aceita, falha só de papel | `GET /api/admin/financial-report` | 403 (não 401) | ✅ 403 |
| 13 | Login admin seed | `POST /api/login` | 200 + token | ✅ 200 |
| 14 | Claims do token | decodificação do payload | `sub=1, role=admin, exp-iat=3600` | ✅ |
| 15 | Admin válido em rota guardada | `GET /api/admin/financial-report` | 200 | ✅ 200 |
| 16 | Admin válido em usuário inexistente (guarda passou) | `DELETE /api/users/999` | 404 | ✅ 404 |
| 17 | Admin válido: deleção com cascade | `DELETE /api/users/1` | 200 | ✅ 200 |
| 18 | Rota guardada sem header pós-mutações | `GET /api/admin/financial-report` | 401 | ✅ 401 |
| 19 | Checkout público sem regressão | `POST /api/checkout` | 200 | ✅ 200 |
| 20 | Rota inexistente (errorHandler) | `GET /inexistente` | 404 | ✅ 404 |

### Boot 2 — `ADMIN_NAME/ADMIN_EMAIL/ADMIN_PASSWORD` via env

| # | Caso | Esperado | Obtido |
|---|---|---|---|
| 21 | Credencial demo (`leonan@fullcycle.com.br/123`) com override ativo | 401 | ✅ 401 |
| 22 | Nova credencial do env emite token | 200 | ✅ 200 |
| 23 | Token emitido tem `role=admin` | admin | ✅ admin |
| 24 | Novo admin em rota guardada | 200 | ✅ 200 |

### Boot 3 — banco LEGADO (tabela `users` sem coluna `role`) → migração

| # | Caso | Esperado | Obtido |
|---|---|---|---|
| 25 | Usuário do banco legado loga após `ALTER TABLE ADD COLUMN role` | 200 | ✅ 200 |
| 26 | Usuário legado migra como `user` (sem promoção automática) | user | ✅ user |
| 27 | Usuário legado em rota admin | 403 | ✅ 403 |

---

## 2. task-manager-api (PR #8 + guarda do #6) — 47/47

### Boot 1 — banco novo com seed (joao=admin, maria=user, pedro=manager)

**Rejeição (401) em `POST /users`:**

| # | Caso | Esperado | Obtido |
|---|---|---|---|
| 1 | Sem header | 401 | ✅ |
| 2 | Esquema `Basic` | 401 | ✅ |
| 3 | Token estático `dev_admin_token` | 401 | ✅ |
| 4 | Assinatura adulterada | 401 | ✅ |
| 5 | Assinatura não-ASCII `abc.é` (antes do fix `3535e19`: 500) | 401 | ✅ 401 |
| 6 | Assinado com OUTRO secret | 401 | ✅ |
| 7 | Expirado (`exp = agora-5`) | 401 | ✅ |
| 8 | Limite: `exp == agora` | 401 | ✅ |
| 9 | Formato legado `1:<hmac>` (esquema antigo, hmac correto) | 401 | ✅ |
| 10 | Formato legado `1.<hmac>` (ponto no lugar de `:`) | 401 | ✅ |
| 11 | Login senha errada | 401 | ✅ |

**Papel não autorizado (403):**

| # | Caso | Rota | Esperado | Obtido |
|---|---|---|---|---|
| 12–16 | manager (pedro) | `POST /users`, `PUT/DELETE /users/<id>`, `PUT/DELETE /categories/<id>` | 403 | ✅ ×5 |
| 17 | user (maria) | `POST /users` | 403 | ✅ |

**Happy path:**

| # | Caso | Esperado | Obtido |
|---|---|---|---|
| 18 | Login admin seed | 200 + token | ✅ |
| 19 | Claims do token | `sub=1, role=admin, exp-iat=3600` | ✅ |
| 20–24 | Rotas públicas `GET /health`, `/users`, `/tasks`, `/categories`, `/reports/summary` | 200 | ✅ ×5 |

**Guarda do último administrador ativo (PR #6) — rejeições 409:**

| # | Caso | Esperado | Obtido |
|---|---|---|---|
| 25 | Rebaixar o último admin (`PUT /users/1 {role:user}`) | 409 | ✅ |
| 26 | Desativar o último admin (`{active:false}`) | 409 | ✅ |
| 27 | Deletar o último admin (`DELETE /users/1`) | 409 | ✅ |

**Mutações do admin + invalidação imediata (papel lido do banco):**

| # | Caso | Esperado | Obtido |
|---|---|---|---|
| 28 | Admin em `POST /users` | 201 | ✅ |
| 29 | Admin promove usuário a admin | 200 | ✅ |
| 30 | Token antigo (`role=user`) após promoção → papel do banco | 200 | ✅ |
| 31 | Admin rebaixa o promovido | 200 | ✅ |
| 32 | Token antigo após rebaixamento → 403 | 403 | ✅ |
| 33 | Admin desativa usuário | 200 | ✅ |
| 34 | Token de usuário DESATIVADO → 403 (recarregado do banco) | 403 | ✅ |
| 35 | Login de usuário desativado | 403 | ✅ |
| 36 | `POST /categories` (público) | 201 | ✅ |
| 37 | Admin em `PUT /categories/<id>` | 200 | ✅ |
| 38 | Admin em `DELETE /categories/<id>` | 200 | ✅ |
| 39 | Admin deleta usuário não-admin | 200 | ✅ |
| 40 | Admin deleta usuário desativado | 200 | ✅ |
| 41 | Deletar o último admin (pós-limpeza) → 409 de novo | 409 | ✅ |
| 42 | `GET /users` segue público pós-mutações | 200 | ✅ |
| 43 | Rota guardada sem header pós-mutações | 401 | ✅ |

### Boot 2 — `TOKEN_TTL_SECONDS=3` (expiração real)

| # | Caso | Esperado | Obtido |
|---|---|---|---|
| 44 | Login com TTL=3 | 200 | ✅ |
| 45 | Claim `exp - iat` | 3 | ✅ |
| 46 | Token ainda válido passa a guarda (corpo vazio → 400 validação) | 400 | ✅ |
| 47 | Token após 4.5s → expiração real | 401 | ✅ |

---

## 3. code-smells-project (PR #7 re-execução + fix não-ASCII) — 28/28

### Boot 1 — banco novo (Admin=admin@loja.com, João=cliente)

**Rejeição (401) em `GET /usuarios`:** casos 1–9 idênticos ao padrão acima (sem header, Basic, estático, adulterada, **não-ASCII `abc.é` → 401, não 500**, outro secret, expirado, `exp == agora`, login senha errada) — ✅ ×9.

**Papel não autorizado (403):**

| # | Caso | Rota | Esperado | Obtido |
|---|---|---|---|---|
| 10 | `tipo=cliente` em rota admin-only | `GET /usuarios` | 403 | ✅ |
| 11 | `tipo=cliente` em rota admin-only | `POST /admin/reset-db` | 403 | ✅ |
| 12 | Cliente vendo OUTRO usuário | `GET /usuarios/1` | 403 | ✅ |

**Happy path:**

| # | Caso | Esperado | Obtido |
|---|---|---|---|
| 13 | Login admin seed | 200 + token | ✅ |
| 14 | Claims do token | `sub=1, tipo=admin, exp-iat=3600` | ✅ |
| 15 | Admin em `GET /usuarios` | 200 | ✅ |
| 16 | Cliente vendo a si próprio | 200 | ✅ |
| 17 | Limite `exp = agora+5` → assinatura aceita (403 de papel, não 401) | 403 | ✅ |

**Mutações + pós-reset:**

| # | Caso | Esperado | Obtido |
|---|---|---|---|
| 18 | Admin em `POST /admin/reset-db` | 200 | ✅ |
| 19 | Login após reset → 401 (reset apaga usuários; seed só roda no boot) | 401 | ✅ |
| 20 | Token admin antigo após reset → 200 lista vazia | 200 | ✅ **(ver Achado B)** |
| 21 | `GET /usuarios` sem header pós-reset | 401 | ✅ |

**Público/não-regressão:** `GET /`, `GET /produtos`, `GET /health` → 200 ✅ ×3; rota guardada sem header → 401 ✅.

### Boot 2 — `TOKEN_TTL_SECONDS=1` (expiração real)

| # | Caso | Esperado | Obtido |
|---|---|---|---|
| 26 | Login com TTL=1 | 200 | ✅ |
| 27 | Claim `exp - iat` | 1 | ✅ |
| 28 | Token após 2.5s → expiração real | 401 | ✅ |

---

## Achados

### A. Tudo documentado foi confirmado em runtime
Os três apps emitem e verificam token HMAC-SHA256 a partir de `SECRET_KEY` (env), com payload `{sub, role|tipo, iat, exp}`; rejeitam token estático, adulterado, de outro secret, não-ASCII, de formato legado e expirado; aplicam 403 por papel; o papel do task-manager-api é lido do banco (promoção/rebaixamento/desativação invalidam o token na hora); a expiração de borda `exp <= agora` se comporta exatamente como documentado (`agora == exp` rejeita, `agora + 5` aceita); `TOKEN_TTL_SECONDS` do env é respeitado; a guarda do último admin (#6) bloqueia rebaixamento/desativação/remoção com 409; e as rotas públicas (health, tasks, categorias, checkout, produtos) não regrediram.

### B. Observação (fora do escopo dos PRs, para sua decisão)
No **code-smells-project**, o middleware `require_admin` confia apenas nos **claims do token** e não recarrega o usuário do banco. Observado em runtime: após `POST /admin/reset-db` (que apaga todos os usuários), um token admin emitido antes do reset continua aceito (`200`, lista vazia) até expirar. O **task-manager-api** não tem esse comportamento desde o PR #8 (recarrega do banco e recheca existência/atividade). O impacto no code-smells é limitado — não existe rota de remoção de usuário e o reset é operação admin-only — mas é a mesma classe do AP-CRIT-03 ("token sobrevive à remoção do usuário"). **Não é regressão dos PRs #7/#8** (o PR #8 mirou só o task-manager-api); se quiser, abro um item para alinhar o code-smells ao mesmo padrão de recarga do banco.

### C. Notas de método (problemas do harness, não do produto)
Durante a construção da bateria, três resultados enganosos foram traçados até a mecânica antes de qualquer conclusão:
1. Tokens forjados com assinatura `hexdigest` (formato Python) são corretamente rejeitados pelo Node, que compara comprimento com a assinatura `base64url` (48 ≠ 32 bytes) — o forjador passou a emitir os dois formatos;
2. Com `TOKEN_TTL_SECONDS=1`, o token expirava entre o login e a próxima requisição do harness (401 correto do produto) — a margem foi aumentada para TTL=3;
3. A expectativa "login funciona após reset-db" estava errada: `reset_all()` apaga as tabelas e o seed só roda no boot — o 401 pós-reset é o comportamento correto (e motivou o Achado B).

## Como reproduzir

A bateria de verificação vive em `.qwen/verify/` (permanente, versionável;
apenas o `venv-tasks/` é gitignored — ver `.qwen/verify/README.md`):

```bash
bash .qwen/verify/verify_ecommerce.sh    # 27 checks, portas 5091/5095
bash .qwen/verify/verify_task_manager.sh # 47 checks, portas 5092/5096 (usa venv-tasks/)
bash .qwen/verify/verify_code_smells.sh  # 28 checks, portas 5093/5097
```

Cada script: sobe o app com banco novo, `SECRET_KEY` fixa de teste e portas
dedicadas; verifica o bind da porta antes de afirmar qualquer resultado; roda
rejeição → papel → happy path → mutações → público; remove os bancos ao final.
Saída completa desta execução: `out-ecommerce.log`, `out-task-manager.log`,
`out-code-smells.log` no mesmo diretório.