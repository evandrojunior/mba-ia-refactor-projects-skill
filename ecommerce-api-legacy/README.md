# ecommerce-api-legacy

API de e-commerce/LMS (fluxo de checkout de cursos) em Node.js/Express, refatorada
para uma arquitetura MVC limpa a partir do desafio `refactor-arch`.

## Como rodar

```bash
npm install
npm start
```

A aplicação sobe em `http://localhost:3000`. O banco SQLite é em memória e já
carrega os *seeds* automaticamente no boot. As variáveis de ambiente têm
*defaults* de desenvolvimento (veja `.env.example`); em produção, defina
`SECRET_KEY`, `PAYMENT_GATEWAY_KEY`, `ADMIN_EMAIL`, `ADMIN_PASSWORD` etc.

> Não existe token estático de administração neste projeto: os segredos são
> lidos do ambiente e `SECRET_KEY` assina os tokens. Quando `SECRET_KEY` não é
> definida, uma chave aleatória é gerada a cada boot — então o token emitido
> antes do restart deixa de ser válido.

## Estrutura (MVC)

```text
src/
├── app.js              # Composition root / factory (createApp)
├── config/
│   └── index.js        # Config (env) + constantes de domínio
├── database/
│   └── db.js           # Wrapper promisified do SQLite, FK ON, schema + seed
├── models/             # Repositórios (acesso a dados, queries parametricas)
│   ├── userModel.js
│   ├── courseModel.js
│   ├── enrollmentModel.js
│   ├── paymentModel.js
│   └── auditLogModel.js
├── services/           # Cross-cutting + orquestração
│   ├── authService.js  # Hash/scrypt de senhas + assinatura/verificação de token HMAC
│   ├── paymentService.js
│   ├── checkoutService.js
│   ├── reportService.js
│   └── logger.js       # Logger que mascara cartões
├── controllers/        # Orquestração de use-cases
│   ├── checkoutController.js
│   ├── reportController.js
│   └── userController.js
├── views/              # Rotas finas + formatador de resposta
│   ├── checkoutRoutes.js
│   ├── reportRoutes.js
│   ├── userRoutes.js
│   └── responseView.js
└── middlewares/
    ├── appError.js     # AppError com statusCode
    ├── authGuard.js    # Guarda de token assinado (HMAC) + papel admin
    └── errorHandler.js # Handler centralizado
```

## Endpoints

| Método | Rota | Auth | Descrição |
|--------|------|------|-----------|
| POST   | `/api/login` | — | Autentica e emite token HMAC-SHA256 assinado (`sub`, `role`, `iat`, `exp`) |
| POST   | `/api/checkout` | — | Cria usuário (se novo), matrícula, pagamento e log de auditoria |
| GET    | `/api/admin/financial-report` | Bearer (token assinado, `admin`) | Relatório financeiro por curso |
| DELETE | `/api/users/:id` | Bearer (token assinado, `admin`) | Remove usuário (cascata em matrículas/pagamentos) |

### Notas de segurança

- **Autenticação (`AP-CRIT-03`):** `POST /api/login` valida a credencial
  (`scrypt` + `timingSafeEqual`) e emite um token **HMAC-SHA256 assinado com
  `SECRET_KEY`** do ambiente, contendo identidade (`sub`), papel (`role`),
  emissão (`iat`) e expiração (`exp`). As rotas `/api/admin/*` e
  `DELETE /api/users/:id` exigem `Authorization: Bearer <token>` e verificam a
  assinatura em tempo constante, a expiração e o papel `admin`. **Não existe
  token estático compartilhado** (`AUTH_TOKEN`/`dev_admin_token`) em lugar
  nenhum: header ausente, esquema errado, assinatura adulterada e token
  expirado devolvem `401`; token válido de não-admin devolve `403`.
- **Senhas:** armazenadas com `scrypt` + salt (`authService`); o seed não usa
  mais texto puro.
- **Segredos:** nenhum segredo é fixado no código; tudo vem de variáveis de
  ambiente (`.env.example`). Números de cartão e chaves de gateway **não** são
  logados.
- **Contratos preservados:** os nomes de campos de requisição legados
  (`usr`, `eml`, `pwd`, `c_id`, `card`) continuam aceitos; a resposta de
  sucesso do checkout mantém `{ msg, enrollment_id }`.

Exemplos de requisições estão em `api.http`: a primeira requisição faz `POST
/api/login` e captura o token assinado na variável `adminToken`, reutilizada
nas requisições administrativas seguintes.

## Relatório de auditoria

O relatório de auditoria completo (14 achados) está em
`reports/audit-ecommerce-api-legacy.md`.
