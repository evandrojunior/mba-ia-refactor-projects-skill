# task-manager-api

API de gestão de tarefas em Python/Flask, organizada em camadas MVC.

## Como rodar

```bash
pip install -r requirements.txt
cp .env.example .env              # preencha as variáveis
set -a; . ./.env; set +a          # a aplicação não lê o .env sozinha
python seed.py                    # APAGA os dados existentes e recria os de exemplo
python app.py
```

A aplicação sobe em `http://localhost:5000`. O banco SQLite fica em `instance/tasks.db`.

## Variáveis de ambiente

| Variável | Efeito | Se ausente |
|---|---|---|
| `SECRET_KEY` | assina os tokens | chave aleatória por execução, com aviso; os tokens caem ao reiniciar |
| `SEED_ADMIN_PASSWORD` | senha de `joao@email.com` (admin) | o seed não cria admin |
| `SEED_USER_PASSWORD` | senha de `maria@email.com` | senha aleatória descartada |
| `SEED_MANAGER_PASSWORD` | senha de `pedro@email.com` | senha aleatória descartada |
| `TOKEN_TTL_SECONDS` | validade do token | 3600 |
| `HOST` | endereço de escuta | `127.0.0.1` |
| `PORT` | porta | 5000 |
| `FLASK_DEBUG` | `1` liga o depurador (nunca em rede) | desligado |

As senhas precisam de 4 caracteres ou mais.

## Autenticação

```bash
curl -X POST http://localhost:5000/login -H 'Content-Type: application/json' \
  -d "{\"email\": \"joao@email.com\", \"password\": \"$SEED_ADMIN_PASSWORD\"}"
curl http://localhost:5000/tasks -H "Authorization: Bearer <token>"
```

| Rota | Acesso |
|---|---|
| `GET /`, `GET /health`, `GET /categories`, `POST /login` | público |
| `POST /users` | público para `role=user`; outros papéis exigem admin |
| `GET/PUT /users/<id>`, `GET /users/<id>/tasks`, `GET /reports/user/<id>` | o próprio usuário ou admin (`role` e `active`: só admin) |
| `/tasks...` | autenticado; quem não é admin só acessa as próprias tarefas |
| `GET /users`, `DELETE /users/<id>`, `GET /reports/summary`, escrita em `/categories` | admin |

O papel `manager` não tem privilégios além dos de `user`.

## Regras de exclusão

Usuário ou categoria com tarefas não pode ser excluído (409). Para desligar um usuário, envie
`{"active": false}`. O último admin ativo não pode ser excluído, rebaixado ou desativado.

## Banco criado por versões anteriores

Senhas antigas (MD5) não são mais aceitas. Rode `python seed.py`, que apaga todos os dados.

## Estrutura

```
config/       ambiente e constantes
models/       tabelas e consultas
services/     regras de negócio e transações
controllers/  validação e respostas HTTP
routes/       URLs e nível de acesso
middlewares/  autenticação e erros
utils/        relógio UTC e erros de domínio
app.py        composição (create_app)
```
