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
