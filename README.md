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
  - `refactoring-playbook.md` — 12 padrões de transformação concretos com exemplos de código antes/depois.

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
- **Shadowing de módulo.** O pacote `database/` (com `__init__.py` vazio) sombreamento o módulo `database.py`, causando `ImportError`. A refatoração resolveu isso reexportando a API pública em `database/__init__.py` a partir de `database/db.py` e removendo o módulo flat legado.
- **Preservar contratos externos.** A refatoração precisou manter os paths HTTP, métodos e status codes originais (exceto a backdoor `POST /admin/query`, que foi removida por ser uma vulnerabilidade crítica). O `SKILL.md` inclui a regra "Preserve External Contracts" e o `refactoring-playbook.md` tem um padrão específico para "remover endpoint vulnerável com documentação".

## Resultados

### Resumo dos Relatórios de Auditoria

| Projeto | Stack | CRITICAL | HIGH | MEDIUM | LOW | Total |
|---|---|---|---|---|---|---|
| code-smells-project | Python / Flask 3.1 | 5 | 7 | 6 | 5 | **23** |
| ecommerce-api-legacy | Node.js / Express 4.18.2 | 3 | 4 | 4 | 3 | **14** |
| task-manager-api | Python / Flask (SQLAlchemy) | — | — | — | — | *pendente* |

> As colunas de `task-manager-api` serão preenchidas após a execução da skill nesse projeto.

### Comparação Antes/Depois — code-smells-project

**Antes (monólito legado + camada MVC não conectada):**
```text
app.py                # 146 linhas — roteamento + admin + health + DB singleton
controllers.py        # 292 linhas — CRUD + validação + DB + notificações (fat controller)
models.py             # 314 linhas — SQL + regra + formatação + seed (god module)
database.py           #  86 linhas — singleton global mutável + schema + seed
```

**Depois (MVC completo, ~3.400 LOC em camadas):**
```text
app.py                        # 58 linhas — composition root (create_app)
config/settings.py            # 64 linhas — env vars + constantes de negócio
database/db.py                # 113 linhas — conexão por request, schema + seed (hash)
models/produto_model.py       # 107 linhas — repositório parametrizado, sem N+1
models/usuario_model.py       # 82 linhas  — hash, DTO sem senha
models/pedido_model.py        # 103 linhas — LEFT JOIN, transação, cancelamento
models/relatorio_model.py     # 33 linhas  — agregação com tiers de desconto
controllers/                  # 4 arquivos — orquestração fina por domínio
views/                        # 6 arquivos — blueprints + envelope JSON
services/                     # 3 arquivos — security (HMAC), validation, notification
middlewares/                  # 3 arquivos — errors, error_handler, auth guards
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

### Comparação Antes/Depois — ecommerce-api-legacy

**Antes (God Class legado + config util, ~180 LOC em 3 arquivos):**
```text
src/AppManager.js   # 141 linhas — God Class: conexão + todas as rotas + SQL raw + regra + validação + formatação
src/utils.js        #  25 linhas — config hardcoded + badCrypto (hash inseguro customizado)
src/app.js          #  14 linhas — entry point com banco e seed inline
```

**Depois (MVC completo, ~740 LOC em 23 arquivos):**
```text
src/app.js                       #  94 linhas — composition root (createApp)
src/config/index.js              #  34 linhas — env vars + constantes de negócio
src/database/db.js               # 125 linhas — conexão injetada, schema + seed (hash seguro)
src/middlewares/appError.js      #  11 linhas — classe de erro de aplicação
src/middlewares/errorHandler.js  #  19 linhas — error handler + notFound centralizados
src/middlewares/authGuard.js     #  16 linhas — guard de token Bearer (admin/destrutivo)
src/models/                      #  5 arquivos — repositórios por entidade (user, course, enrollment, payment, auditLog)
src/services/                    #  5 arquivos — auth (scrypt), payment, checkout (transação), report, logger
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
# Boot + endpoints após refatoração (npm start / node src/app.js)
[INFO] ecommerce-api-legacy rodando na porta 3998
[INFO] Processando checkout { card: '****1111' }        # nº de cartão mascarado nos logs

POST /api/checkout   { cardNumber: '4111...', courseId: 1 }  → 200 {"msg":"Sucesso","enrollment_id":2}
POST /api/checkout   { cardNumber: '5111...', courseId: 1 }  → 400 {"error":"Pagamento recusado"}
GET  /api/admin/financial-report (sem token)            → 401 {"error":"Não autorizado"}
GET  /api/admin/financial-report (com Bearer token)     → 200 [ { "course":"Clean Architecture", "revenue":997, ... } ]
DELETE /api/users/:id (sem token)                       → 401 {"error":"Não autorizado"}
```

### Observações sobre Comportamento em Stacks Diferentes

- **Monólito completo (code-smells-project):** a skill identificou 23 findings, incluindo a detecção de que a camada MVC nova já existia mas não estava conectada — um perfil "half-migration broken" que exige reconciliação em vez de recriação.
- **God Class em outra stack (ecommerce-api-legacy, Node.js/Express):** a skill detectou o mesmo perfil de "God Class" do projeto 1, mas em JavaScript. A Fase 3 se adaptou à stack: transformou o *callback hell* (`sqlite3` error-first, 4 níveis aninhados) em `async/await` centralizado em repositórios; substituiu o `badCrypto` por uma KDF salteada (`node:crypto scryptSync` + `timingSafeEqual`); moveu todas as credenciais para env vars com defaults de desenvolvimento documentados; e adicionou transação atômica + `foreign keys` + guard de token Bearer nos endpoints admin/destrutivos — sem quebrar o contrato HTTP original. Isso prova que a skill é agnóstica de tecnologia (14 findings, aplicação validada rodando).
- **Projeto 3 (task-manager-api):** a execução da skill no `task-manager-api` (Python/Flask com organização parcial) está pendente. O relatório `audit-project-3.md` será gerado quando a skill for executada nele.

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
curl -X POST http://127.0.0.1:5000/login -H "Content-Type: application/json" -d '{"email":"admin@loja.com","senha":"admin123"}'
```
