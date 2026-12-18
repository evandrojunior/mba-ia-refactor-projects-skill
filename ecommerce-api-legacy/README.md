# ecommerce-api-legacy

LMS API (com fluxo de checkout) em Node.js/Express usada como entrada do desafio `refactor-arch`.

## Como rodar

```bash
npm install
npm start
```

A aplicação sobe em `http://localhost:3000`. O banco SQLite é em memória e já carrega seeds automaticamente no boot.

## Variáveis de ambiente

São lidas do ambiente do processo (a aplicação não carrega arquivo `.env`).

| Variável | Para que serve | Se não for definida |
|---|---|---|
| `PORT` | porta HTTP | 3000 |
| `TOKEN_SECRET` | chave que assina os tokens | chave aleatória por execução, com aviso no log |
| `ADMIN_EMAIL` | e-mail da conta admin | nenhum admin é criado |
| `ADMIN_PASSWORD` | senha da conta admin | nenhum admin é criado |
| `SEED_USER_PASSWORD` | senha do usuário de exemplo | senha aleatória descartada |

Sem admin, o relatório financeiro e a remoção de usuários ficam inacessíveis. Para habilitá-los, defina as variáveis antes de iniciar:

```bash
export ADMIN_EMAIL=...
export ADMIN_PASSWORD=...
npm start
```

## Rotas

| Método | Rota | Acesso |
|---|---|---|
| POST | `/api/checkout` | público; se o e-mail já tem conta, exige a senha dela |
| POST | `/api/login` | público; devolve `{ "token": "..." }`, válido por 1 hora |
| GET | `/api/admin/financial-report` | admin (`Authorization: Bearer <token>`) |
| DELETE | `/api/users/:id` | admin; recusa (409) usuário com matrículas e o último admin |

Exemplos de requisições estão em `api.http`. Eles usam `ADMIN_EMAIL`, `ADMIN_PASSWORD` e `STUDENT_PASSWORD` (senha escolhida para as contas criadas pelos exemplos) do ambiente em que o editor foi aberto.
