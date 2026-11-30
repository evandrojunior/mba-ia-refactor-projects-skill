# code-smells-project

API de E-commerce em Python/Flask, refatorada para MVC (desafio `refactor-arch`). Relatório de auditoria em `reports/audit-project-code-smells-project.md`.

## Como rodar

```bash
pip install -r requirements.txt
python app.py
```

A aplicação sobe em `http://127.0.0.1:5000`. O banco SQLite (`loja.db`) é criado no primeiro boot, com produtos e usuários de exemplo (`admin@loja.com` / `admin123`, `joao@email.com` / `123456`).

Configuração por variáveis de ambiente (ver `.env.example`): `SECRET_KEY`, `FLASK_DEBUG`, `DB_PATH`, `HOST`, `PORT`.

## Autenticação

`POST /login` devolve `token` (Bearer, assinado com HMAC). Enviar em `Authorization: Bearer <token>`.

| Acesso | Rotas |
|---|---|
| Público | `GET /`, `GET /health`, `GET /produtos`, `GET /produtos/busca`, `GET /produtos/<id>`, `POST /usuarios`, `POST /login` |
| Autenticado | `POST /pedidos`, `GET /pedidos/usuario/<id>`, `GET /usuarios/<id>` (próprio usuário, ou admin) |
| Admin | `POST/PUT/DELETE /produtos`, `GET /usuarios`, `GET /pedidos`, `PUT /pedidos/<id>/status`, `GET /relatorios/vendas`, `POST /admin/reset-db` |

`POST /admin/query` (SQL arbitrário) foi removido.

## Estrutura

```
app.py            composition root (create_app)
config/           settings (env) e constantes de domínio
database/         conexão por requisição, schema e seed
models/           persistência com queries parametrizadas
controllers/      orquestração dos casos de uso
views/            rotas (blueprints), validação de entrada e respostas
services/         segurança (hash/token), notificações, relatório
middlewares/      autenticação e tratamento de erros
```
