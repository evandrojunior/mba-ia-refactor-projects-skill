# code-smells-project

API de E-commerce em Python/Flask, refatorada para uma arquitetura MVC limpa
(camadas `config` / `database` / `models` / `controllers` / `views` / `services` /
`middlewares`) pela skill `refactor-arch`.

## Como rodar

```bash
pip install -r requirements.txt
python app.py
```

A aplicação sobe em `http://localhost:5000`. O banco SQLite (`loja.db`) é criado
automaticamente no primeiro boot, já com produtos e usuários de exemplo.

## Arquitetura (MVC)

```text
app.py                  Composition root (create_app): config + db + middlewares + views
config/settings.py      Config por env-var + constantes de negócio (sem segredo hardcoded)
database/db.py          Conexão por request (Flask `g`), FK ON, schema + seed (senhas em HASH)
models/                 Repositórios por domínio (SQL parametrizado, transações, DTOs sem senha)
controllers/            Orquestração de use-cases (validação + regras, sem SQL/HTTP)
views/                  Blueprints + envelope JSON consistente (roteamento/parsing/serialização)
services/               Cross-cutting: security (hash/HMAC), validation, notification
middlewares/            Erros centralizados + guardas de auth/admin
```

## Segurança (corrigido vs. legado)

- **SQL Injection** → todas as queries parametrizadas (`?`); busca dinâmica por
  `conditions`/`params`.
- **Senha em texto plano** → hash adaptativo `pbkdf2:sha256` (werkzeug); DTOs
  NUNCA expõem `senha`; `/login` emite token HMAC assinado.
- **Segredo hardcoded/vazado** → `SECRET_KEY` via env; `/health` não mais expõe
  `secret_key`/`db_path`/`debug`.
- **Backdoor `POST /admin/query`** (execução de SQL arbitrário do cliente) →
  **removida**. `POST /admin/reset-db` agora exige token de administrador.
- **N+1 em pedidos** → montagem por `LEFT JOIN` em uma única consulta.
- **Estado global mutável** → conexão por request (`flask.g` + `teardown`).
- **Falhas engolidas** → handler de erro centralizado (sem vazar internals).

## Endpoints

```text
GET    /                       # índice
GET    /health                 # status (sem segredos)
GET    /produtos               # lista
GET    /produtos/busca         # busca (q, categoria, preco_min, preco_max)
GET    /produtos/<id>
POST   /produtos               # criar (validado)
PUT    /produtos/<id>          # atualizar (validado)
DELETE /produtos/<id>
GET    /usuarios               # lista (sem senha)
GET    /usuarios/<id>
POST   /usuarios               # criar (senha gravada em hash)
POST   /login                  # autentica e emite token
POST   /pedidos                # cria pedido (transação)
GET    /pedidos
GET    /pedidos/usuario/<id>
PUT    /pedidos/<id>/status    # altera status (cancela → devolve estoque)
GET    /relatorios/vendas
POST   /admin/reset-db         # exige token admin
```

> **Nota de contrato:** `POST /admin/query` foi removida por ser uma vulnerabilidade
> crítica (execução de SQL livre, sem autenticação). Os demais caminhos HTTP, métodos e
> status codes foram preservados; `senha` foi removida das respostas e `token` foi adicionado
> em `/login` (mudanças aditivas, não quebram consumidores).
