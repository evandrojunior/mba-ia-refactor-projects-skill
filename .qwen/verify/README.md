# Bateria de verificação em runtime — tokens assinados e auth

Scripts de verificação reusáveis que **sobem as três aplicações de verdade**
(Node/Express e Flask com SQLite) e provam, com HTTP real, que os ajustes dos
PRs #7 e #8 (token HMAC-SHA256 assinado com identidade, papel e expiração) e
a guarda do último administrador ativo (PR #6) funcionam conforme documentado.

Resultado da execução de referência (2026-12-15, HEAD `3535e19`): **102/102
checks** — 27 (ecommerce-api-legacy) + 47 (task-manager-api) + 28
(code-smells-project). Relatório completo: `reports/validacao-runtime-pr7-pr8.md`
na raiz do repo.

## Uso

```bash
# A partir da raiz do repositório:
bash .qwen/verify/verify_ecommerce.sh     # portas 5091 (principal) / 5095 (TTL)
bash .qwen/verify/verify_task_manager.sh  # portas 5092 / 5096 — usa venv-tasks/
bash .qwen/verify/verify_code_smells.sh   # portas 5093 / 5097 — usa o .venv do projeto
```

Cada script termina com `PASS ou FAIL por caso, um resumo "N passaram, M
falharam" e exit code 0 somente se nenhum caso falhar. Portas e caminhos podem
ser sobrescritos por env (`PORT`, `PORT_TTL`); os scripts recusam subir se a
porta já estiver em uso.

## Como cada script funciona (higiene de evidência)

1. **Banco novo por boot** em `mktemp`-style dentro deste diretório
   (`*.db`, removidos ao final) — casos de borda nunca herdam estado;
2. **`SECRET_KEY` fixa de teste** via env, permitindo forjar tokens
   adversariais com o mesmo algoritmo dos apps (`forge_token.py`);
3. **Bind da porta confirmado** (polling HTTP) antes de qualquer asserção —
   uma resposta de um processo velho na porta nunca é aceita como evidência;
4. **Ordem fixa dos casos**: rejeição (401) → papel não autorizado (403) →
   happy path → mutações → público/não-regressão, para que nenhum caso
   contamine o outro (ex.: a deleção do último usuário só roda depois de
   todos os 401/403);
5. **`forge_token.py <segredo> <sub> <papel> <exp_delta> [hex|b64url]`**:
   forja tokens no formato de cada stack — `hex` (hexdigest, apps Flask) ou
   `b64url` (assinatura base64url sem padding, ecommerce Node). Delta
   negativo = token já expirado.

## Dependências

- `ecommerce-api-legacy`: usa o `node_modules/` do próprio projeto (Express +
  sqlite3);
- `code-smells-project`: usa o `.venv/` do próprio projeto (Flask);
- `task-manager-api`: usa `venv-tasks/` (deste diretório, gitignored). Se
  estiver ausente, recrie com:

```bash
python3.12 -m venv .qwen/verify/venv-tasks
.qwen/verify/venv-tasks/bin/pip install -r task-manager-api/requirements.txt
```

## Arquivos

| Arquivo | Papel |
|---|---|
| `verify_ecommerce.sh` | 27 checks: token assinado, migração da coluna `role`, override do admin via env, banco legado |
| `verify_task_manager.sh` | 47 checks: token assinado, papel lido do banco, TTL real, guarda do último admin (409), formato legado |
| `verify_code_smells.sh` | 28 checks: token assinado, fix não-ASCII, reset-db, TTL real |
| `forge_token.py` | Forjador de tokens HMAC para casos adversariais |
| `out-*.log` | Saída bruta da execução de referência (2026-12-15) |
| `venv-tasks/` | Dependências do task-manager-api (gitignored) |

## Manutenção

- Ao mudar o formato do token em qualquer app, atualize `forge_token.py` e os
  checks correspondentes;
- Os casos de borda de expiração dependem de comparação de relógio em segundos
  (`exp <= agora`): mantenha deltas ≥ 5s para forjar e margens folgadas nos
  sleeps de TTL (o histórico desta bateria tem uma corrida documentada com
  `TOKEN_TTL_SECONDS=1` — ver seção C do relatório);
- Este diretório é ferramenta de verificação, não faz parte das aplicações:
  nada aqui é importado pelos apps.