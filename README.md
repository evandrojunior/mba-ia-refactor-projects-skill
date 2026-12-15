# README

Minhas respostas para o projeto

## Análise Manual

### code-smells-project

- SQL Injection Threat
  - Arquivo: app.py (Endpoint /admin/query)
  - Severidade: CRITICAL
  - Descrição: O endpoint recebe a query a ser executada como uma propriedade e a roda no banco sem validações.
  - Impacto: Permite ataques e manipulação irrestrita de dados no banco.

- Falta de Autenticação e Autorização nos Endpoints Administrativos
  - Arquivo: app.py (Endpoints /admin/reset-db e /admin/query)
  - Severidade: CRITICAL
  - Descrição: Realizam alterações no banco de dados e podem ser chamados por qualquer ator sem necessidade de autenticação nem autorização validada.
  - Impacto: Permite manipular o banco de dados como o atacante quiser.

- Exposição de Credenciais
  - Arquivo: app.py e controllers.py (Endpoint /health)
  - Severidade: CRITICAL
  - Descrição: A chave secreta (minha-chave-super-secreta-123) está hardcoded no arquivo app.py e exposta no endpoint /health.
  - Impacto: Vazamento de segredo de aplicação em endpoint público.

- Violação do Padrão MVC
  - Arquivo: controllers.py e models.py
  - Severidade: HIGH
  - Descrição: A lógica de negócios, validações e manipulação de banco de dados estão misturadas nos arquivos.
  - Impacto: Dificulta a manutenção e a testabilidade do projeto.

- Consultas N+1
  - Arquivo: models.py
  - Severidade: MEDIUM
  - Descrição: As funções que listam pedidos executam queries adicionais dentro de loops para buscar os itens de cada pedido.
  - Impacto: Gargalo de performance moderado e sobrecarga no banco de dados.

- Armazenamento de Senhas em Texto Plano
  - Arquivo: models.py (Funções criar_usuario e login_usuario)
  - Severidade: MEDIUM
  - Descrição: Manipulam e armazenam as senhas dos usuários diretamente como texto plano no banco de dados, sem qualquer aplicação de hash ou criptografia.
  - Impacto: Comprometimento imediato das credenciais em caso de vazamento do banco.

- Falta de Tratamento de Transações e Rollback
  - Arquivo: models.py (Função criar_pedido)
  - Severidade: MEDIUM
  - Descrição: Realiza múltiplas operações de inserção e atualização de estoque sequencialmente, mas não implementa um bloco de tratamento de exceções com rollback.
  - Impacto: Pode deixar o banco em estado inconsistente caso ocorra um erro no meio do processo.

- Uso de Prints para Simular Notificações e Logs
  - Arquivo: controllers.py (Funções criar_pedido e atualizar_status_pedido)
  - Severidade: LOW
  - Descrição: Utilizam chamadas a print para simular envios de email, SMS, push e notificações.
  - Impacto: Ausência de um serviço ou biblioteca de logging estruturado.

- Magic Numbers no Cálculo de Descontos
  - Arquivo: models.py (Função relatorio_vendas)
  - Severidade: LOW
  - Descrição: Utiliza valores numéricos fixos (ex: 10000, 5000, 0.1, 0.05) directly na lógica condicional.
  - Impacto: Falta de constantes descritivas, prejudicando a legibilidade.

### ecommerce-api-legacy

- Exposição de Credenciais em Código
  - Arquivo: utils.js (Linhas 2-5)
  - Severidade: CRITICAL
  - Descrição: Credenciais sensíveis de banco de dados (dbPass), gateway de pagamento (paymentGatewayKey) e SMTP estão hardcoded diretamente no código-fonte.
  - Impacto: Qualquer pessoa com acesso ao repositório obtém acesso irrestrito aos ambientes de produção e serviços externos.

- Criptografia Fraca / Algoritmo Customizado Inseguro
  - Arquivo: utils.js (Linhas 17-23) e AppManager.js (Linha 68)
  - Severidade: HIGH
  - Descrição: A função badCrypto implementa um hash customizado baseado em repetição de Base64 truncado, em vez de utilizar algoritmos seguros como bcrypt ou Argon2.
  - Impacto: As senhas dos usuários ficam extremamente vulneráveis a ataques de força bruta e reversão.

- Gargalo de Performance / Consultas N+1 no Relatório
  - Arquivo: AppManager.js (Linhas 80-129)
  - Severidade: MEDIUM
  - Descrição: O endpoint /api/admin/financial-report executa queries SQL aninhadas dentro de loops (forEach) para buscar matrículas, usuários e pagamentos individualmente.
  - Impacto: Degradação severa de performance e sobrecarga no banco de dados conforme o volume de dados cresce.

- Inconsistência de Integridade Referencial (Delete Órfão)
  - Arquivo: AppManager.js (Linhas 131-137)
  - Severidade: MEDIUM
  - Descrição: A deleção de usuários em /api/users/:id remove apenas o registro da tabela users, deixando registros órfãos vinculados em enrollments e payments.
  - Impacto: Corrupção lógica dos dados e relatórios financeiros distorcidos.

- Nomenclatura Ruim e Variáveis Excessivamente Curtas
  - Arquivo: AppManager.js (Linhas 29-33)
  - Severidade: LOW
  - Descrição: Uso de variáveis com nomes obscuros e de uma única letra (u, e, p, cid, cc) no endpoint de checkout.
  - Impacto: Prejudica a legibilidade e a manutenção do código.

- Uso de Console.log em Produção / Magic Numbers
  - Arquivo: AppManager.js (Linha 45) e utils.js (Linha 19)
  - Severidade: LOW
  - Descrição: Uso de console.log direto para registrar operações e presença de números mágicos (ex: validação de cartão iniciando com "4", loop fixo de 10000).
  - Impacto: Falta de observabilidade estruturada e código engessado.

### task-manager-api

- Armazenamento de Senhas com Hash Inseguro (MD5)
  - Arquivo: models/user.py (Linhas 27-32)
  - Severidade: CRITICAL
  - Descrição: As senhas dos usuários são hasheadas utilizando o algoritmo MD5, que é obsoleto e vulnerável a colisões e ataques de força bruta/rainbow tables.
  - Impacto: Comprometimento grave da segurança das credenciais dos usuários.

- Exposição de Senha de SMTP em Código
  - Arquivo: services/notification_service.py (Linhas 9-10)
  - Severidade: CRITICAL
  - Descrição: Credenciais de acesso ao servidor SMTP (`taskmanager@gmail.com` / `senha123`) estão hardcoded diretamente na classe.
  - Impacto: Risco de sequestro da conta de email para envio de spam ou phishing.

- Consultas N+1 na Listagem de Tasks
  - Arquivo: routes/task_routes.py (Linhas 40-55)
  - Severidade: MEDIUM
  - Descrição: Ao listar as tasks, o código executa queries adicionais (User.query.get e Category.query.get) dentro do loop para cada tarefa.
  - Impacto: Gargalo de performance moderado e sobrecarga no banco de dados.

- Consultas N+1 na Listagem de Categorias
  - Arquivo: routes/report_routes.py (Linhas 157-165)
  - Severidade: MEDIUM
  - Descrição: O endpoint /categories executa uma query Task.query.filter_by().count() dentro do loop para cada categoria retornada.
  - Impacto: Degradação de performance na listagem de categorias.

- Código Duplicado na Verificação de Atraso (Overdue)
  - Arquivo: models/task.py, routes/user_routes.py, routes/task_routes.py
  - Severidade: LOW
  - Descrição: A lógica para verificar se uma task está atrasada (due_date < datetime.utcnow()) é repetida manualmente em múltiplos arquivos em vez de reutilizar o método is_overdue() do model.
  - Impacto: Violação do princípio DRY, dificultando a manutenção.

- Retorno de Senha Hasheada no Payload da API
  - Arquivo: models/user.py (Linha 21)
  - Severidade: LOW
  - Descrição: O método to_dict() do model User inclui o campo password, expondo o hash MD5 nas respostas JSON dos endpoints.
  - Impacto: Exposição desnecessária de dados sensíveis (mesmo hasheados).

## Construção da Skill

### Decisões de Design

A skill `refactor-arch` foi projetada com três princípios centrais:

- **Fluxo sequencial em 3 fases com gate obrigatório.** A execução segue estritamente Fase 1 (Análise, read-only) → Fase 2 (Auditoria, read-only + pausa para confirmação) → Fase 3 (Refatoração + validação). O gate na Fase 2 é inegociável: a skill nunca cria, modifica ou apaga um arquivo antes de o humano revisar o relatório e confirmar explicitamente.
- **Carga progressiva de referências.** O `SKILL.md` não contém todo o conhecimento de domínio embutido. Em vez disso, ele instrui o agente a carregar apenas os arquivos de referência relevantes para a fase atual: `project-analysis.md` na Fase 1, `anti-patterns-catalog.md` na Fase 2, e `mvc-guidelines.md` + `refactoring-playbook.md` na Fase 3. Isso mantém o contexto do agente enxuto e direcionado.
- **Estrutura de referência modular.** Os 5 arquivos de referência são autocontidos e independentes:
  - `project-analysis.md` — heurísticas para detecção de linguagem, framework, banco de dados, domínio e mapeamento de arquitetura.
  - `anti-patterns-catalog.md` — 15 anti-patterns com sinais de detecção concretos, severidade e remediação, cobrindo segurança, MVC/SOLID, performance, qualidade e APIs obsoletas.
  - `report-template.md` — formato exato dos blocos de saída da Fase 1, 2 e 3 (headings, estrutura de cada finding).
  - `mvc-guidelines.md` — regras das camadas MVC alvo, responsabilidades de cada camada e estratégias de adaptação (monólito vs. projeto parcialmente organizado).
  - `refactoring-playbook.md` — 11 padrões de transformação concretos com exemplos de código antes/depois.

### Anti-patterns no Catálogo

O catálogo inclui **15 anti-patterns** distribuídos por severidade:

| Severidade | Quantidade | Exemplos |
|---|---|---|
| CRITICAL | 4 | SQL Injection / Execução de SQL arbitrário, Hardcoded Credentials / Secret Exposure, Missing Auth / Fake Auth, God Class / God Module |
| HIGH | 4 | Insecure Password Storage, Fat Controllers / Business Logic in Routes, Tight Coupling / Global Mutable State, Missing Transactions / Referential Integrity |
| MEDIUM | 4 | N+1 Query Bottleneck, Deprecated APIs, Decentralized / Swallowed Error Handling, Code Duplication / Missing Validation |
| LOW | 3 | Magic Numbers, Poor Naming, Dead Code / Unused Imports |

### Agnosticidade de Tecnologia

A skill é agnóstica de tecnologia por meio de três mecanismos:

1. **Detecção dinâmica na Fase 1.** O agente lê os manifests (`requirements.txt`, `package.json`, `go.mod`, etc.) e inspeciona os arquivos-fonte para identificar linguagem, framework e arquitetura — nunca assume nada antes.
2. **Padrões de referência multi-idioma.** O `anti-patterns-catalog.md` e o `refactoring-playbook.md` incluem exemplos em Python (Flask/SQLAlchemy) e Node.js (Express/sqlite3), além de padrões genéricos (transações, DI, validação) que se aplicam a qualquer stack.
3. **Estrutura de refatoração adaptável.** A Fase 3 não impõe uma estrutura fixa; ela define as *responsabilidades* de cada camada (config, models, controllers, views, services, middlewares) e deixa o agente adaptar os nomes de diretórios e idiomas à stack detectada.

### Desafios Encontrados e Como Resolveu

- **Projeto com migração parcial.** O `code-smells-project` tinha uma camada MVC nova (models, controllers, views, services, middlewares) escrita mas **não conectada** — o `app.py` ainda importava do monólito legado (`controllers.py`, `models.py`, `database.py`). A skill precisou detectar que os módulos novos existiam mas não estavam wirados, e a refatoração precisou conectar-os (não criá-los do zero). A `project-analysis.md` inclui heurística para "half-migration broken" (arquivos novos sem imports ativos).
- **God Controllers em projeto "organizado" (task-manager-api).** O `task-manager-api` já possuía `models/`, `routes/`, `services/`, `utils/` — mas os blueprints `routes/` (733 linhas totais) funcionavam como God Controllers com ORM, validação, hashing e regra de negócio embutidos. A skill detectou que a "organização em pastas" não equivalia a MVC — a Fase 3 precisou **extrair** a lógica dos blueprints para `controllers/` e **conectar** os `services/` existentes (que estavam parcialmente desconectados, como `notification_service.py` com credenciais hardcoded e `utils/helpers.py` majoritariamente morto). A `mvc-guidelines.md` inclui a estratégia "parcialmente camadas, porém quebrado": reconciliar e elevar as camadas existentes em vez de recriar do zero.
- **Shadowing de módulo.** O pacote `database/` (com `__init__.py` vazio) sombreamento o módulo `database.py`, causando `ImportError`. A refatoração resolveu isso reexportando a API pública em `database/__init__.py` a partir de `database/db.py` e removendo o módulo flat legado.
- **Precedência das recomendações CRITICAL/HIGH sobre preservação de contratos.** Na primeira execução da Fase 3 no `code-smells-project`, a regra de preservar contratos externos levou o agente a proteger apenas `POST /admin/reset-db` e manter `GET /usuarios` e `GET /usuarios/<id>` abertos, contrariando a `Recommendation` do achado `HIGH` no relatório (`reports/audit-project-1.md`). A Regra 5 e a Fase 3 do `SKILL.md` (além de `mvc-guidelines.md` e `refactoring-playbook.md`) foram ajustadas para exigir a aplicação **por inteiro** de cada `Recommendation` `CRITICAL`/`HIGH`, deixando explícito que ela **prevalece** sobre a preservação de contratos quando as duas conflitam (ex.: retornar `401`/`403` em rotas protegidas, remover campos sensíveis ou remover backdoors como `POST /admin/query`), e a refatoração/validação foi reexecutada no `code-smells-project`.
- **Bloqueio de escalação de privilégio em `POST /users` e `PUT /users/<id>` (`task-manager-api`).** Na primeira refatoração do `task-manager-api`, apenas `DELETE /users/<id>` e `PUT/DELETE /categories/<id>` receberam `@requires_admin`, enquanto `POST /users` e `PUT /users/<id>` permaneceram abertos e aceitando `role` no corpo — permitindo que um anônimo criasse ou promovesse um `admin`, obtivesse um token válido via `/login` e voltasse a excluir usuários. A Fase 3 do `SKILL.md`, o `mvc-guidelines.md` e o `refactoring-playbook.md` (novo **Pattern 11** + checklist **Anti-Escalation** na validação) foram reforçados para exigir proteção integral de todo o ciclo de gestão de usuários e `role`. Na reexecução em `task-manager-api`, `POST /users` e `PUT /users/<id>` passaram a exigir `@requires_admin`, `requires_admin` passou a validar `user.is_admin()` (`role == "admin"`) preenchendo `g.current_user`, e `UserController` passou a exigir `actor.is_admin()` como defesa em profundidade.
- **Token estático como "fake auth" em Node (`ecommerce-api-legacy`).** O achado `AP-CRIT-03` recomendava guard com token assinado (HMAC/JWT) a partir de `SECRET_KEY`, mas a primeira Fase 3 comparava um Bearer fixo (default `dev_admin_token`) e o `config.secretKey` nunca era usado. A causa raiz estava na própria skill: a seção Node do Pattern 11 aceitava o token estático como alternativa e a Fase 3 não exigia explicitamente token assinado. `SKILL.md` (Core Rule 5 + Fase 3), `refactoring-playbook.md` (Pattern 11 com before/after de Node + Signed-Token Check), `anti-patterns-catalog.md` (sinais e remediação do AP-CRIT-03) e `mvc-guidelines.md` foram reforçados para exigir assinatura/verificação de token em qualquer stack — comparação com segredo estático compartilhado continua sendo fake auth, mesmo quando env-driven. Na reexecução, `ecommerce-api-legacy` ganhou `POST /api/login` emitindo token HMAC-SHA256 (`sub`/`role`/`iat`/`exp`), `authGuard` com verificação real via `timingSafeEqual` + expiração + papel admin, e a coluna `role` em `users` (seed admin); a validação em runtime confirmou `401` para o estático `dev_admin_token`, assinatura tampered e token expirado, `403` para não-admin e `200` para admin válido.
- **Token assinado sem identidade nem expiração (`task-manager-api`).** Ao varrer o repositório atrás do mesmo achado `AP-CRIT-03` nos outros projetos, o `task-manager-api` também emitia um token assinado, mas no formato `user_id:hmac(user_id)`: sem `exp` e sem papel, ou seja, um token válido para sempre e sem autofalha quando o usuário era rebaixado ou removido. `services/auth_service.py` passou a emitir `body.assinatura` com payload JSON (`sub`, `role`, `iat`, `exp`) assinado por HMAC-SHA256 a partir de `SECRET_KEY` (+ `TOKEN_TTL_SECONDS` em `config/settings.py` e `.env.example`), e `middlewares/auth_middleware.py` passou a verificar assinatura e expiração antes de recarregar o usuário do banco — o papel é sempre autorizado a partir do banco, nunca do claim do token, então rebaixar, desativar ou remover um usuário invalida suas requisições imediatamente. Tokens no formato legado são rejeitados com `401`.

## Resultados

### Resumo dos Relatórios de Auditoria

| Projeto | Stack | CRITICAL | HIGH | MEDIUM | LOW | Total |
|---|---|---|---|---|---|---|
| code-smells-project | Python / Flask 3.1 | 5 | 7 | 6 | 5 | **23** |
| ecommerce-api-legacy | Node.js / Express 4.18.2 | 3 | 4 | 4 | 3 | **14** |
| task-manager-api | Python / Flask 3.0.0 (SQLAlchemy) | 4 | 4 | 4 | 3 | **15** |

### Comparação Antes/Depois — code-smells-project

**Antes (monólito legado + camada MVC não conectada):**
```text
app.py                # 146 linhas — roteamento + admin + health + DB singleton
controllers.py        # 292 linhas — CRUD + validação + DB + notificações (fat controller)
models.py             # 314 linhas — SQL + regra + formatação + seed (god module)
database.py           #  86 linhas — singleton global mutável + schema + seed
```

**Depois (MVC completo, 1.438 LOC em 27 arquivos Python substantivos + 6 `__init__.py`):**
```text
app.py                        #  65 linhas — composition root (create_app)
config/settings.py            #  67 linhas — env vars + constantes de negócio (CORS restrito por padrão)
database/db.py                # 144 linhas — conexão por request, schema + seed (hash)
models/produto_model.py       # 111 linhas — repositório parametrizado, sem N+1
models/usuario_model.py       #  72 linhas — hash, DTO sem senha
models/pedido_model.py        # 137 linhas — LEFT JOIN, transação, cancelamento
models/relatorio_model.py     #  35 linhas — agregação com tiers de desconto
models/sistema_model.py       #  25 linhas — queries de health e reset atômico
controllers/                  #   5 arquivos — orquestração fina por domínio (incl. auth/ownership e sistema)
views/                        #   7 arquivos — blueprints (zero SQL) + envelope JSON
services/                     #   3 arquivos — security (HMAC), validation (incl. e-mail), notification
middlewares/                  #   3 arquivos — errors, error_handler, auth guards (`require_auth`, `require_admin`, `current_user`)
```

### Checklist de Validação — code-smells-project

#### Fase 1 — Análise
- [x] Linguagem detectada corretamente → Python 3.9.6
- [x] Framework detectado corretamente → Flask 3.1.1 + flask-cors 5.0.1
- [x] Domínio descrito corretamente → API de E-commerce (produtos, usuários, pedidos, relatórios)
- [x] Número de arquivos analisados condiz com a realidade → 12 arquivos Python substantivos

#### Fase 2 — Auditoria
- [x] Relatório segue o template definido nos arquivos de referência
- [x] Cada finding tem arquivo e linhas exatos
- [x] Findings ordenados por severidade (CRITICAL → LOW)
- [x] Mínimo de 5 findings identificados → 23 findings
- [x] Detecção de APIs deprecated incluída (werkzeug transitivo, `datetime.utcnow()` no catálogo)
- [x] Skill pausa e pede confirmação antes da Fase 3

#### Fase 3 — Refatoração
- [x] Estrutura de diretórios segue padrão MVC
- [x] Configuração extraída para módulo de config (sem hardcoded)
- [x] Models criados para abstrair dados
- [x] Views/Routes separadas para roteamento
- [x] Controllers concentram o fluxo da aplicação
- [x] Error handling centralizado
- [x] Entry point claro (`app.py` como composition root)
- [x] Aplicação inicia sem erros
- [x] Endpoints originais respondem corretamente

### Logs de Validação — code-smells-project

```text
# Validação após reexecução da Fase 3 (app.test_client() + compileall)
2026-12-04 11:14:08,225 INFO loja.database: Banco inicializado em .../test_loja.db

# /health sem segredos vazados e CORS restrito (sem wildcard "*")
GET  /health -> 200 {"ambiente": "producao", "counts": {"pedidos": 0, "produtos": 10, "usuarios": 3}, "database": "connected", "status": "ok", "versao": "1.0.0"}
CORS Origin check (https://evil.example) -> Access-Control-Allow-Origin=None

# Login com proteção contra SQL Injection e emissão de token HMAC (sem senha)
POST /login (SQLi: "' OR '1'='1") -> 401 {"erro": "Email ou senha inválidos", "sucesso": false}
POST /login (admin@loja.com)     -> 200 token=eyJzdWIiOiAxLCAidGlwbyI6...
POST /login (joao@email.com, id=2) -> 200 token=eyJzdWIiOiAyLCAidGlwbyI6...

# /usuarios e /usuarios/<id> protegidos conforme Recommendation HIGH (require_admin / require_auth + ownership)
GET  /usuarios (sem token)               -> 401 {"erro": "Autenticação necessária", "sucesso": false}
GET  /usuarios (token cliente)           -> 403 {"erro": "Acesso restrito a administradores", "sucesso": false}
GET  /usuarios (token admin)             -> 200 (3 usuarios, senha ausente)
GET  /usuarios/1 (sem token)             -> 401 {"erro": "Autenticação necessária", "sucesso": false}
GET  /usuarios/1 (token cliente id=2)    -> 403 {"erro": "Acesso restrito ao próprio usuário ou a administradores", "sucesso": false}
GET  /usuarios/2 (próprio cliente id=2)  -> 200 {"criado_em": "2026-12-04 14:14:07", "email": "joao@email.com", "id": 2, "nome": "João Silva", "tipo": "cliente"}
GET  /usuarios/2 (token admin)           -> 200 {"criado_em": "2026-12-04 14:14:07", "email": "joao@email.com", "id": 2, "nome": "João Silva", "tipo": "cliente"}
POST /usuarios (email inválido)          -> 400 {"erro": "Email inválido", "sucesso": false}
POST /usuarios (tipo=admin sem auth)     -> 403 {"erro": "Apenas administradores podem criar usuários administradores", "sucesso": false}
POST /usuarios (cadastro cliente)        -> 201 {"dados": {"id": 4}, "sucesso": true}

# Produtos, pedidos, cancelamento com devolução de estoque e relatório
GET  /produtos                           -> 200 (10 itens)
CRUD /produtos (+busca +validação)       -> OK
POST /pedidos                            -> 201 {"dados": {"pedido_id": 1, "total": 6599.79}, "mensagem": "Pedido criado com sucesso", "sucesso": true}
INFO loja.notifications: Pedido 1 criado para usuario 2 (notificacoes de e-mail/SMS/push enfileiradas)
GET  /relatorios/vendas                  -> 200 {"desconto_aplicavel": 329.99, "faturamento_bruto": 6599.79, "faturamento_liquido": 6269.8, "pedidos_aprovados": 0, "pedidos_cancelados": 0, "pedidos_pendentes": 1, "ticket_medio": 6599.79, "total_pedidos": 1}
PUT  /pedidos/1/status=cancelado         -> 200 (estoque restaurado: 10)

# Rotas admin protegidas por require_admin; backdoor de SQL livre removida
POST /admin/query (backdoor antiga)      -> 404
POST /admin/reset-db (sem token)         -> 401 {"erro": "Autenticação necessária", "sucesso": false}
POST /admin/reset-db (token cliente)     -> 403 {"erro": "Acesso restrito a administradores", "sucesso": false}
POST /admin/reset-db (token admin)       -> 200 {"mensagem": "Banco de dados resetado", "sucesso": true}
POST /admin/reset-db (assinatura não-ASCII) -> 401 {"erro": "Autenticação necessária", "sucesso": false}
```

### Comparação Antes/Depois — ecommerce-api-legacy

**Antes (God Class legado + config util, ~180 LOC em 3 arquivos):**
```text
src/AppManager.js   # 141 linhas — God Class: conexão + todas as rotas + SQL raw + regra + validação + formatação
src/utils.js        #  25 linhas — config hardcoded + badCrypto (hash inseguro customizado)
src/app.js          #  14 linhas — entry point com banco e seed inline
```

**Depois (MVC completo, ~833 LOC em 23 arquivos):**
```text
src/app.js                       #  94 linhas — composition root (createApp)
src/config/index.js              #  40 linhas — env vars + constantes de negócio
src/database/db.js               # 137 linhas — conexão injetada, schema + migração da coluna role + seed (hash seguro + papel admin)
src/middlewares/appError.js      #  11 linhas — classe de erro de aplicação
src/middlewares/errorHandler.js  #  19 linhas — error handler + notFound centralizados
src/middlewares/authGuard.js     #  22 linhas — guard de token assinado HMAC + papel admin (admin/destrutivo)
src/models/                      #  5 arquivos — repositórios por entidade (user, course, enrollment, payment, auditLog)
src/services/                    #  5 arquivos — auth (scrypt + token HMAC), payment, checkout (transação), report, logger
src/controllers/                 #  3 arquivos — orquestração fina (checkout, report, user)
src/views/                       #  4 arquivos — rotas finas (HTTP → controller) + envelope JSON
```

### Checklist de Validação — ecommerce-api-legacy

#### Fase 1 — Análise
- [x] Linguagem detectada corretamente → JavaScript / Node.js
- [x] Framework detectado corretamente → Express 4.18.2 + sqlite3 5.1.6
- [x] Domínio descrito corretamente → API de LMS/E-commerce com fluxo de checkout
- [x] Número de arquivos analisados condiz com a realidade → 3 arquivos JS substantivos (+ `api.http`)

#### Fase 2 — Auditoria
- [x] Relatório segue o template definido nos arquivos de referência
- [x] Cada finding tem arquivo e linhas exatos
- [x] Findings ordenados por severidade (CRITICAL → LOW)
- [x] Mínimo de 5 findings identificados → 14 findings
- [x] Detecção de APIs deprecated incluída (callback hell / error-first do `sqlite3`)
- [x] Skill pausa e pede confirmação antes da Fase 3

#### Fase 3 — Refatoração
- [x] Estrutura de diretórios segue padrão MVC
- [x] Configuração extraída para módulo de config (sem hardcoded — env vars com defaults de dev)
- [x] Models criados para abstrair dados
- [x] Views/Routes separadas para roteamento
- [x] Controllers concentram o fluxo da aplicação
- [x] Error handling centralizado
- [x] Entry point claro (`app.js` como composition root)
- [x] Aplicação inicia sem erros
- [x] Endpoints originais respondem corretamente

### Logs de Validação — ecommerce-api-legacy

```text
# Boot + endpoints com token assinado após reexecução da Fase 3 (SECRET_KEY de env; node src/app.js)
[INFO] ecommerce-api-legacy rodando na porta 4123

# POST /api/login emite token HMAC-SHA256 (sub/role/iat/exp; sem token estático)
POST /api/login (admin leonan@fullcycle.com.br)   → 200 {"msg":"Login realizado com sucesso","token":"eyJzdWIiOjEsInJvbGUiOiJh...","user":{"id":1,"name":"Leonan","email":"leonan@fullcycle.com.br","role":"admin"}}
POST /api/login (senha errada)                    → 401 {"error":"Email ou senha inválidos"}
POST /api/login (sem credenciais)                 → 400 {"error":"Bad Request"}

# Endpoints admin/destrutivos protegidos por token assinado (AP-CRIT-03)
GET  /api/admin/financial-report (sem token)                      → 401 {"error":"Não autorizado"}
GET  /api/admin/financial-report (Bearer estático dev_admin_token)→ 401 {"error":"Não autorizado"}
GET  /api/admin/financial-report (assinatura tampered)            → 401 {"error":"Não autorizado"}
GET  /api/admin/financial-report (assinatura não-ASCII)          → 401 {"error":"Não autorizado"}
GET  /api/admin/financial-report (token admin válido)             → 200 [ { "course":"Clean Architecture", "revenue":997, ... } ]
DELETE /api/users/1 (sem token)                                   → 401 {"error":"Não autorizado"}
DELETE /api/users/1 (token não-admin, usuário do checkout)        → 403 {"error":"Acesso restrito a administradores"}
DELETE /api/users/1 (token admin válido)                          → 200 {"msg":"Usuário deletado. Matrículas e pagamentos foram removidos em cascata.","deleted_user_id":1}
# Token expirado (TOKEN_TTL_SECONDS=1)                            → 401 {"error":"Não autorizado"}

# Checkout sem regressão
POST /api/checkout (cartão VISA 4111...) → 200 {"msg":"Sucesso","enrollment_id":2}
POST /api/checkout (cartão não-VISA 5111...) → 400 {"error":"Pagamento recusado"}
```

### Comparação Antes/Depois — task-manager-api

**Antes (parcialmente camadas mas com God Controllers + vulnerabilidades, ~1152 LOC em 11 arquivos):**
```text
app.py                          #  34 linhas — config hardcoded (SECRET_KEY, DB_URI, debug=True, host=0.0.0.0)
database.py                     #   3 linhas — singleton global `db = SQLAlchemy()`, sem FK pragma
models/user.py                  #  38 linhas — MD5 sem sal, password vazada no to_dict()
models/task.py                  #  60 linhas — FKs sem ondelete, datetime.utcnow() deprecated
models/category.py              #  21 linhas
routes/task_routes.py           # 299 linhas — God Controller: ORM + validação + regra + N+1 + print
routes/user_routes.py           # 211 linhas — God Controller: ORM + hash MD5 inline + token falso
routes/report_routes.py         # 223 linhas — God Controller: agregação N+1 + validação inline
services/notification_service.py#  48 linhas — SMTP credentials hardcoded, print em vez de logging
utils/helpers.py                # 116 linhas — código morto, imports não usados, regex duplicada
seed.py                         #  99 linhas
```

**Depois (MVC completo com config/controllers/middlewares, ~1352 LOC em 25 arquivos):**
```text
app.py                          #  64 linhas — composition root (create_app factory)
.env.example                    #  17 linhas — documentação de variáveis de ambiente
config/settings.py              #  42 linhas — env vars + constantes de negócio (sem hardcoded)
database/__init__.py            #  34 linhas — SQLAlchemy + PRAGMA foreign_keys=ON (connect listener)
models/user.py                  #  37 linhas — pbkdf2:sha256 via werkzeug, to_dict() sem password
models/task.py                  #  44 linhas — FK ondelete CASCADE/SET NULL, is_overdue() DRY
models/category.py              #  21 linhas
models/__init__.py              #   3 linhas — registra ORM models
routes/task_routes.py           #  60 linhas — blueprint fino → TaskController
routes/user_routes.py           #  60 linhas — blueprint fino → UserController + @requires_admin (POST/PUT/DELETE)
routes/report_routes.py         #  50 linhas — blueprint fino → ReportController + @requires_admin
routes/__init__.py              #   1 linha
controllers/task_controller.py  # 206 linhas — orquestração CRUD + joinedload (elimina N+1)
controllers/user_controller.py  # 163 linhas — auth, validação, registro/atualização com guard de admin
controllers/report_controller.py#  64 linhas — delega para ReportService
controllers/__init__.py         #   1 linha
services/auth_service.py        #  34 linhas — HMAC token generation + verification
services/notification_service.py#  65 linhas — SMTP via config, logging estruturado
services/report_service.py      # 163 linhas — agregação com joinedload/subqueryload (elimina N+1)
services/__init__.py            #   1 linha
middlewares/auth_middleware.py  #  52 linhas — @requires_auth / @requires_admin (`user.is_admin()`)
middlewares/error_handler.py    #  26 linhas — centralized AppError → HTTP mapping
middlewares/__init__.py         #   1 linha
utils/exceptions.py             #  33 linhas — typed errors (ValidationError, UnauthorizedError, etc.)
utils/time.py                   #  13 linhas — utc_now() (single source, sem datetime.utcnow())
utils/__init__.py               #   1 linha
seed.py                         # 112 linhas — modernizado com SQLAlchemy 2.0 delete() API
```

**Destaques da refatoração:**
- Rotas reduzidas de **733 → 170 linhas** (77% de redução) ao extrair lógica para `controllers/`
- `utils/helpers.py` (116 linhas, majoritariamente código morto) eliminado — funcionalidades úteis redistribuídas para `config/settings.py` (constantes) e `utils/exceptions.py` + `utils/time.py`
- `database.py` (3 linhas, sem FK) substituído por `database/__init__.py` (34 linhas, com `PRAGMA foreign_keys=ON`)
- Adicionados `config/`, `controllers/`, `middlewares/`, `services/auth_service.py`, `services/report_service.py`
- `requirements.txt` reduzido: `marshmallow` e `requests` (nunca importados) removidos
- `python-dotenv` agora efetivamente carregado em `config/settings.py`

### Checklist de Validação — task-manager-api

#### Fase 1 — Análise
- [x] Linguagem detectada corretamente → Python 3.9.6
- [x] Framework detectado corretamente → Flask 3.0.0 + Flask-SQLAlchemy 3.1.1 + Flask-CORS 4.0.0
- [x] Domínio descrito corretamente → API de Task Manager (tasks, users, categories) + relatórios/notificações
- [x] Número de arquivos analisados condiz com a realidade → 15 arquivos Python substantivos | 1158 LOC

#### Fase 2 — Auditoria
- [x] Relatório segue o template definido nos arquivos de referência
- [x] Cada finding tem arquivo e linhas exatos
- [x] Findings ordenados por severidade (CRITICAL → LOW)
- [x] Mínimo de 5 findings identificados → 15 findings
- [x] Detecção de APIs deprecated incluída (`datetime.utcnow()`, `Model.query.get()`, `type() == list`)
- [x] Skill pausa e pede confirmação antes da Fase 3

#### Fase 3 — Refatoração
- [x] Estrutura de diretórios segue padrão MVC
- [x] Configuração extraída para módulo de config (sem hardcoded — `.env.example` + env vars)
- [x] Models criados para abstrair dados (FKs com `ondelete`, `to_dict()` sem password)
- [x] Views/Routes separadas para roteamento (blueprints finos, zero SQL)
- [x] Controllers concentram o fluxo da aplicação
- [x] Error handling centralizado (`middlewares/error_handler.py` + `utils/exceptions.py`)
- [x] Entry point claro (`app.py` como composition root via `create_app()`)
- [x] Aplicação inicia sem erros
- [x] Endpoints originais respondem corretamente

### Logs de Validação — task-manager-api

```text
# Boot + seed + endpoints + anti-escalação após reexecução da Fase 3
$ python seed.py
Seed concluído com sucesso!
  3 usuários
  4 categorias
  10 tasks

$ python -m compileall -q app.py seed.py config database models controllers routes services middlewares utils

GET  /health                       → 200 {"status":"ok","timestamp":"..."}
GET  /tasks                        → 200 (10 items, includes user_name, category_name, overdue)
GET  /tasks/search?priority=invalid→ 400 {"error":"Prioridade inválida"}
GET  /users                        → 200 (3 items, password NOT in payload ✓)
GET  /categories                   → 200 (4 items, with task_count via subqueryload)
GET  /reports/summary              → 200 (aggregated stats with user_productivity)
POST /login (admin joao@email.com) → 200 {"message":"Login realizado com sucesso","user":{...},"token":"eyJzdWIiOjEsInJvbGUiOiJh..."}
POST /login (user maria@email.com) → 200
POST /login (manager pedro@...)    → 200
POST /login (senha errada)         → 401 {"error":"Credenciais inválidas"}

# Proteção integral & anti-escalação em POST/PUT/DELETE /users e /categories
POST   /users (sem token, role=admin)       → 401 {"error":"Token de autenticação ausente"}
POST   /users (token user, role=admin)      → 403 {"error":"Acesso negado: requer papel de admin"}
POST   /users (token manager, role=admin)   → 403 {"error":"Acesso negado: requer papel de admin"}
POST   /users (token falso fake-jwt-token-1)→ 401 {"error":"Token inválido ou expirado"}
PUT    /users/2 (sem token, role=admin)     → 401 {"error":"Token de autenticação ausente"}
PUT    /users/2 (token user, role=admin)    → 403 {"error":"Acesso negado: requer papel de admin"}
PUT    /users/3 (token manager, role=admin) → 403 {"error":"Acesso negado: requer papel de admin"}
DELETE /users/2 (sem token)                 → 401 {"error":"Token de autenticação ausente"}
DELETE /users/2 (token user)                → 403 {"error":"Acesso negado: requer papel de admin"}
POST   /users (token admin)                 → 201 (user criado sem password no payload)
PUT    /users/<id> (token admin)            → 200
DELETE /users/<id> (token admin)            → 200 {"message":"Usuário deletado com sucesso"}
PUT    /categories/1 (sem token)            → 401
DELETE /categories/1 (sem token)            → 401
PUT    /categories/1 (token admin)          → 200

# Token assinado (HMAC-SHA256 a partir de SECRET_KEY; sem token estático)
POST /login (admin)                         → 200 {"token":"eyJzdWIiOjEsInJvbGUiOiJh..."}
     payload do token                       → {"sub":1,"role":"admin","iat":...,"exp":...}
POST /users (assinatura adulterada)         → 401 {"error":"Token inválido ou expirado"}
POST /users (esquema Basic, não Bearer)     → 401 {"error":"Token de autenticação ausente"}
POST /users (Bearer estático dev_admin_token) → 401 {"error":"Token inválido ou expirado"}
POST /users (formato legado "1:<hmac>")     → 401 {"error":"Token inválido ou expirado"}
POST /users (assinatura não-ASCII "abc.é")  → 401 {"error":"Token inválido ou expirado"}
POST /users (token expirado, TOKEN_TTL_SECONDS=1 e agora ≥ exp) → 401
DELETE /categories/4 (token expirado)       → 401
PUT /users/3 {role:admin} + token manager   → 403 (papel lido do banco, não do token)
```

### Observações sobre Comportamento em Stacks Diferentes

- **Monólito completo (code-smells-project):** a skill identificou 23 findings, incluindo a detecção de que a camada MVC nova já existia mas não estava conectada — um perfil "half-migration broken" que exige reconciliação em vez de recriação.
- **God Class em outra stack (ecommerce-api-legacy, Node.js/Express):** a skill detectou o mesmo perfil de "God Class" do projeto 1, mas em JavaScript. A Fase 3 se adaptou à stack: transformou o *callback hell* (`sqlite3` error-first, 4 níveis aninhados) em `async/await` centralizado em repositórios; substituiu o `badCrypto` por uma KDF salteada (`node:crypto scryptSync` + `timingSafeEqual`); moveu todas as credenciais para env vars com defaults de desenvolvimento documentados; e adicionou transação atômica + `foreign keys` + guard de token **assinado** HMAC-SHA256 com papel admin nos endpoints admin/destrutivos (emitidos via `POST /api/login`, sem token estático) — sem quebrar o contrato HTTP original. Isso prova que a skill é agnóstica de tecnologia (14 findings, aplicação validada rodando).
- **Projeto parcialmente organizado (task-manager-api, Python/Flask):** a skill detectou 15 findings mesmo em um projeto que já possuía separação `models/routes/services/utils`. O ponto crítico: os "routes" funcionavam como **God Controllers** (299+211+223 = 733 linhas com ORM, validação, hashing e regra de negócio embutidos), e `services/` e `utils/` existiam mas estavam parcialmente desconectados (`helpers.py` com 116 linhas majoritariamente mortas, `notification_service.py` com credenciais hardcoded). A Fase 3 se adaptou ao perfil "parcialmente camadas, porém quebrado": em vez de recriar a estrutura do zero, **extraiu** a lógica dos blueprints gordos para `controllers/` (reduzindo as rotas de 733→170 linhas), **conectou** `config/settings.py` (env vars + `.env.example`), **substituiu** MD5 por `pbkdf2:sha256` (werkzeug), **eliminou** a exposição do hash no `to_dict()`, **adicionou** `middlewares/auth_middleware.py` com guarda `@requires_admin` (`user.is_admin()`) aplicada por inteiro em `POST /users`, `PUT /users/<id>`, `DELETE /users/<id>`, `PUT /categories/<id>` e `DELETE /categories/<id>` (plus defesa em profundidade no `UserController` contra atribuição de `role` por não-admins), com token HMAC-SHA256 assinado por `SECRET_KEY` carregando identidade (`sub`), papel (`role`), emissão (`iat`) e expiração (`exp`) — o papel é sempre autorizado a partir do banco, nunca do claim do token —, **habilitou** `PRAGMA foreign_keys=ON` com `ondelete` policies nos FKs, **substituiu** `datetime.utcnow()` por `utils/time.py` e `Model.query.get()` por `db.session.get()`, **resolveu** os N+1 com `joinedload`/`subqueryload`, **centralizou** o tratamento de erros, **removeu** `marshmallow`/`requests` não usados e **modernizou** o `seed.py` com a API de delete do SQLAlchemy 2.0. A aplicação sobe sem erros e todos os endpoints respondem corretamente com autenticação funcional e sem brecha de escalação de privilégio.

## Como Executar

### Pré-requisitos

- **Ferramenta:** Qwen Code (ou Claude Code / Gemini CLI / OpenAI Codex) instalada e configurada.
- **Python:** 3.9+ com virtualenv para os projetos Python.
- **Node.js:** 18+ com npm para o projeto Node.js.

### Comandos

```bash
# Projeto 1 — code-smells-project (Python/Flask)
cd code-smells-project
qwen "/refactor-arch"

# Projeto 2 — ecommerce-api-legacy (Node.js/Express)
cd ../ecommerce-api-legacy
qwen "/refactor-arch"

# Projeto 3 — task-manager-api (Python/Flask)
cd ../task-manager-api
qwen "/refactor-arch"
```

> Se estiver usando Claude Code, substitua `qwen` por `claude`. Para Gemini CLI ou Codex, use o comando equivalente à invocação de skills na ferramenta escolhida.

### Como Validar

1. **Após a Fase 2**, confira que o relatório contém pelo menos 5 findings, com arquivo e linha exatos, ordenados por severidade.
2. **Confirme a Fase 3** e aguarde a execução da refatoração.
3. **Verifique a saída da Fase 3:** a aplicação deve iniciar sem erros e todos os endpoints originais devem responder corretamente.
4. **Salve o relatório** da Fase 2 em `reports/audit-project-{N}.md` no nível raiz do repositório.
5. **Comite o código refatorado** de cada projeto no repositório.

### Verificação Rápida (code-smells-project)

```bash
cd code-smells-project
python app.py
# Em outro terminal:
curl http://127.0.0.1:5000/health
curl http://127.0.0.1:5000/produtos
curl http://127.0.0.1:5000/usuarios
# -> 401 {"erro":"Autenticação necessária","sucesso":false}
TOKEN=$(curl -s -X POST http://127.0.0.1:5000/login -H "Content-Type: application/json" -d '{"email":"admin@loja.com","senha":"admin123"}' | python -c "import sys,json; print(json.load(sys.stdin)['dados']['token'])")
curl http://127.0.0.1:5000/usuarios -H "Authorization: Bearer $TOKEN"
# -> 200 (lista de usuários sem senha)
```

### Verificação Rápida (ecommerce-api-legacy)

```bash
cd ecommerce-api-legacy
npm install
npm start
# Em outro terminal:

# Checkout com sucesso (cartão VISA, prefixo "4")
curl -X POST http://localhost:3000/api/checkout -H "Content-Type: application/json" -d '{"usr":"Guilherme","eml":"gui@fullcycle.com.br","pwd":"senhaforte","c_id":2,"card":"4111222233334444"}'
# -> 200 { "msg": "Sucesso", "enrollment_id": 2 }

# Checkout com pagamento recusado (cartão não-VISA, prefixo "5")
curl -X POST http://localhost:3000/api/checkout -H "Content-Type: application/json" -d '{"usr":"João","eml":"joao@teste.com","pwd":"senha123","c_id":1,"card":"5111222233334444"}'
# -> 400 { "error": "Pagamento recusado" }

# Login emite token assinado (HMAC-SHA256 a partir de SECRET_KEY; sem token estático)
TOKEN=$(curl -s -X POST http://localhost:3000/api/login -H "Content-Type: application/json" \
  -d '{"email":"leonan@fullcycle.com.br","password":"123"}' | node -pe "JSON.parse(require('fs').readFileSync(0,'utf8')).token")

# Relatório financeiro exige token assinado; o estático dev_admin_token legado é rejeitado
curl http://localhost:3000/api/admin/financial-report
# -> 401 { "error": "Não autorizado" }
curl http://localhost:3000/api/admin/financial-report -H "Authorization: Bearer dev_admin_token"
# -> 401 { "error": "Não autorizado" }
curl http://localhost:3000/api/admin/financial-report -H "Authorization: Bearer $TOKEN"
# -> 200 [ { "course": "Clean Architecture", "revenue": 997, "students": [ ... ] } ]

# Deletar usuário exige token assinado com papel admin; a remoção cascata em matrículas/pagamentos
curl -X DELETE http://localhost:3000/api/users/1 -H "Authorization: Bearer $TOKEN"
# -> 200 { "msg": "Usuário deletado. Matrículas e pagamentos foram removidos em cascata.", "deleted_user_id": 1 }
```

### Verificação Rápida (task-manager-api)

```bash
cd task-manager-api
pip install -r requirements.txt
python seed.py
python app.py
# Em outro terminal:
curl http://127.0.0.1:5000/health
curl http://127.0.0.1:5000/tasks
curl http://127.0.0.1:5000/users
# Tentativa anônima de criar admin é bloqueada (401):
curl -X POST http://127.0.0.1:5000/users -H "Content-Type: application/json" -d '{"name":"Atk","email":"a@b.com","password":"1234","role":"admin"}'
# Login como admin e criação/atualização autenticada:
TOKEN=$(curl -s -X POST http://127.0.0.1:5000/login -H "Content-Type: application/json" -d '{"email":"joao@email.com","password":"1234"}' | python -c "import sys,json; print(json.load(sys.stdin)['token'])")
curl -X POST http://127.0.0.1:5000/users -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{"name":"Novo","email":"novo@email.com","password":"1234","role":"user"}'
```
