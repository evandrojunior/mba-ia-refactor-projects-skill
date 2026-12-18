# code-smells-project

API de E-commerce em Python/Flask usada como entrada do desafio `refactor-arch`.

## Como rodar

```bash
pip install -r requirements.txt
python app.py
```

A aplicação sobe em `http://localhost:5000`. O banco SQLite (`loja.db`) é criado automaticamente no primeiro boot, já com produtos e clientes de exemplo.

Sem variáveis de ambiente, **nenhum administrador é criado** e as contas de exemplo recebem senhas aleatórias. Para ter um admin:

```bash
export SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')"
export ADMIN_PASSWORD='<defina>'
python app.py
```

O admin é `admin@loja.com`. Ele é criado no primeiro boot em que `ADMIN_PASSWORD` estiver definida; mudar a variável depois não troca a senha.

## Variáveis de ambiente

A aplicação não carrega arquivos `.env` sozinha. Veja `.env.example`.

| Variável | Padrão | Efeito |
|---|---|---|
| `SECRET_KEY` | aleatória por execução | assina os tokens |
| `ADMIN_PASSWORD` | sem admin | senha do `admin@loja.com` |
| `SEED_USER_PASSWORD` | aleatória, descartada | senha de `joao@email.com` e `maria@email.com` |
| `DEBUG` | desligado | `1` ou `true` liga o modo debug; não use em rede |
| `HOST` / `PORT` | `0.0.0.0` / `5000` | endereço de escuta |
| `TOKEN_TTL` | `3600` | validade do token em segundos |

## Autenticação

`POST /login` devolve `token`. Envie-o em `Authorization: Bearer <token>`.

| Acesso | Rotas |
|---|---|
| público | `GET /`, `GET /health`, `GET /produtos`, `GET /produtos/busca`, `GET /produtos/<id>`, `POST /usuarios`, `POST /login` |
| autenticado | `POST /pedidos` (para si; admin para qualquer usuário) |
| dono ou admin | `GET /usuarios/<id>`, `GET /pedidos/usuario/<id>` |
| admin | `POST/PUT/DELETE /produtos`, `GET /usuarios`, `GET /pedidos`, `PUT /pedidos/<id>/status`, `GET /relatorios/vendas`, `POST /admin/reset-db` |

`POST /admin/query` foi removida e responde 410. `POST /admin/reset-db` preserva as contas de administrador.

## Banco criado por uma versão anterior

No boot, as senhas em texto puro são convertidas em hash. As senhas antigas do seed são públicas (estão no histórico do git): apague o `loja.db` ou troque-as. Se houver e-mails repetidos, o boot é interrompido com uma mensagem.

## Estrutura

```
app.py          composição e inicialização
config/         leitura do ambiente
routes/         URL, verbo e nível de acesso
controllers/    validação da entrada e resposta
services/       regras de negócio e transações
models/         consultas SQL e serialização
middlewares/    autenticação e erros
database.py     conexão, transações e schema
```
