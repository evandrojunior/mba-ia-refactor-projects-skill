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
`AUTH_TOKEN`, `PAYMENT_GATEWAY_KEY`, `SECRET_KEY` etc.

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
│   ├── authService.js  # Hash/scrypt de senhas (substitui badCrypto)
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
    ├── authGuard.js    # Bearer token (admin/destrutivo)
    └── errorHandler.js # Handler centralizado
```

## Endpoints

| Método | Rota | Auth | Descrição |
|--------|------|------|-----------|
| POST   | `/api/checkout` | — | Cria usuário (se novo), matrícula, pagamento e log de auditoria |
| GET    | `/api/admin/financial-report` | Bearer | Relatório financeiro por curso |
| DELETE | `/api/users/:id` | Bearer | Remove usuário (cascata em matrículas/pagamentos) |

### Notas de segurança

- **Autenticação:** `/api/admin/*` e `DELETE /api/users/:id` exigem
  `Authorization: Bearer <AUTH_TOKEN>` (padrão de dev: `dev_admin_token`).
- **Senhas:** armazenadas com `scrypt` + salt (`authService`); o seed não usa
  mais texto puro.
- **Segredos:** nenhum segredo é fixado no código; tudo vem de variáveis de
  ambiente (`.env.example`). Números de cartão e chaves de gateway **não** são
  logados.
- **Contratos preservados:** os nomes de campos de requisição legados
  (`usr`, `eml`, `pwd`, `c_id`, `card`) continuam aceitos; a resposta de
  sucesso do checkout mantém `{ msg, enrollment_id }`.

Exemplos de requisições (já com o header de token) estão em `api.http`.

## Relatório de auditoria

O relatório de auditoria completo (14 achados) está em
`reports/audit-ecommerce-api-legacy.md`.
