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

A skill `refactor-arch` está em `.claude/skills/refactor-arch/` dos três projetos (cópias idênticas). É escrita em português e não cita projeto, rota nem framework específico.

### Decisões de design

- **`SKILL.md` curto (~90 linhas).** Só tem o fluxo das 3 fases e aponta para seis arquivos em `references/`, lidos no momento em que são necessários.
- **O relatório é um contrato.** Na Fase 2 cada recomendação vira um item atômico e verificável (`R01.1`, `R01.2`...), sem "e" nem "ou". Na Fase 3 o item aplicado só em parte conta como não aplicado. Foi a mudança de design mais importante (ver "Desafios").
- **Matriz de acesso.** A Fase 2 lista toda rota com quem pode chamá-la (anônimo, cliente, dono, admin). A Fase 3 testa cada linha, inclusive o caso negativo (sem token → 401, papel errado → 403).
- **Fase 3 em seis passos:** baseline do app original, plano curto, refatoração, validação em execução, matriz de conformidade e entrega. A skill só imprime "REFACTORING COMPLETE" se nenhum item CRITICAL/HIGH falhar.
- **Pausa obrigatória** entre as Fases 2 e 3, com a pergunta `Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]`.

| Arquivo em `references/` | Para que serve |
|---|---|
| `analise-de-projeto.md` | heurísticas para detectar linguagem, framework, domínio, arquitetura e banco sem depender de nome de arquivo |
| `catalogo-anti-patterns.md` | 20 anti-patterns (AP-01 a AP-20), cada um com sinais de detecção, severidade e "itens mínimos" |
| `template-relatorio.md` | formato exato dos blocos da Fase 1, 2 e 3 |
| `arquitetura-mvc.md` | estrutura MVC alvo, responsabilidade de cada camada, adaptação por stack |
| `playbook.md` | 12 padrões de transformação, com antes/depois em um domínio neutro (biblioteca) |
| `validacao.md` | como subir o app para teste, baseline, 9 verificações pós-refatoração, matriz de conformidade |

### Catálogo de anti-patterns

Cobre segredos e senhas no código (inclui seeds, valores padrão e exemplos), injeção, god file, endpoint perigoso, autenticação/autorização, senha fraca ou em claro, exposição de dados sensíveis, regra de negócio no handler, estado global, escrita em várias etapas e concorrência, debug e erros internos expostos, N+1, validação, duplicação, tratamento de erros, integridade referencial, **APIs deprecated** (tabela de equivalentes para Python/SQLAlchemy/Flask e Node/Express, com a regra de sempre declarar o resultado da checagem), nomes opacos, números mágicos e código morto. Os itens vieram da análise manual dos três projetos, dos critérios do enunciado e das falhas apontadas nas rodadas anteriores.

### Como garanti que é agnóstica

- Nenhum nome de projeto, rota, tabela ou biblioteca nos arquivos de decisão. As tabelas de equivalência por stack ficam só no catálogo (APIs deprecated) e no playbook.
- A Fase 1 detecta a stack lendo manifesto, imports e estrutura. A Fase 3 preserva comando de start, porta e caminhos do projeto, em vez de impor um layout.
- Os exemplos do playbook usam um domínio fictício que não aparece em nenhum dos três projetos.
- A prova é o resultado: a mesma skill, sem ajuste entre projetos, rodou em Flask (dois níveis de organização) e Express.

### Desafios e como resolvi

1. **Recomendação aplicada pela metade.** Nas quatro rodadas anteriores o retorno era sempre o mesmo: o relatório recomendava X (por exemplo autenticar toda a rota sensível) e o código fazia só parte. Cada correção manual virava regra específica de projeto, e código, relatório e skill se afastavam. A solução foi estrutural: recomendações atômicas numeradas, matriz de acesso e matriz de conformidade com `arquivo:linha` e verificação executada para cada item.
2. **Senha padrão no código.** Seed com senha fixa ou valor padrão é segredo no código. A skill agora trata seed, padrão e exemplo como AP-01, e a aplicação sobe sem admin quando a variável da senha não está definida.
3. **Colisão de porta.** Num teste piloto o baseline do app original caiu num container Docker meu que já usava a porta 3000 (as requisições responderam 404 e nada foi alterado). Desde então `validacao.md` proíbe a porta padrão, sorteia uma porta livre, aborta se o processo que escuta não for o que a skill iniciou e mata apenas o PID próprio.
4. **Concorrência.** Escritas do tipo "confere e grava" (estoque, último admin, e-mail único) pedem transação ou `UPDATE` condicional, e a validação dispara pelo menos 10 requisições paralelas.
5. **Evidência isolada.** As execuções que servem de evidência rodaram fora de `~/repos`, com `claude -p "/refactor-arch" --setting-sources project --strict-mcp-config`, para que instruções globais do meu ambiente não influenciassem a skill.

## Resultados

Execução final: skill no commit `4ed599d`, modelo Sonnet, projetos limpos (código original, sem relatórios nem refatoração anteriores). Os relatórios da Fase 2 estão em `reports/`, como a skill os imprimiu, com duas correções manuais descritas mais abaixo.

### Relatórios de auditoria

| Projeto | Stack | Arquivos/linhas (original) | CRITICAL | HIGH | MEDIUM | LOW | Total |
|---|---|---|---|---|---|---|---|
| `code-smells-project` ([relatório](reports/audit-project-1.md)) | Python / Flask 3.1.1 | 4 / 780 | 7 | 5 | 4 | 3 | 19 |
| `ecommerce-api-legacy` ([relatório](reports/audit-project-2.md)) | Node.js / Express 4 | 3 / ~180 | 6 | 5 | 2 | 4 | 17 |
| `task-manager-api` ([relatório](reports/audit-project-3.md)) | Python / Flask 3.0.0 | 15 / 1158 | 5 | 3 | 6 | 3 | 17 |

As três auditorias pararam na pergunta `[y/n]` sem alterar nenhum arquivo (`git status` limpo).

### Antes e depois

| Projeto | Antes | Depois |
|---|---|---|
| `code-smells-project` | `app.py`, `controllers.py`, `models.py` (4 domínios), `database.py` | `app.py` (entry point), `config/`, `routes/`, `controllers/`, `models/`, `services/`, `middlewares/`, `erros.py`, `constantes.py`, `database.py` |
| `ecommerce-api-legacy` | `app.js`, `AppManager.js` (conexão, esquema, seed, rotas, regra e SQL), `utils.js` | `src/app.js`, `src/config/`, `src/routes/`, `src/controllers/`, `src/models/`, `src/services/`, `src/middlewares/`, `src/database/`, `src/lib/` |
| `task-manager-api` | `models/`, `routes/` com regra e consulta, `services/` sem uso, `utils/` | `app.py`, `config/`, `routes/` (só roteamento), `controllers/`, `models/`, `services/` (agora usados), `middlewares/`, `utils/`, `seed.py` |

Houve mudanças de contrato, todas pedidas pelas recomendações e listadas no bloco "Contract changes" que a skill imprime ao final da Fase 3: rotas sensíveis passam a exigir token, `POST /admin/query` responde 410, e o hash de senha deixou de aparecer nas respostas.

### Checklist de validação

A matriz de conformidade da própria skill fechou com todos os itens em PASS: 57 no `code-smells-project`, 49 no `ecommerce-api-legacy` e 45 no `task-manager-api` (151 no total), sem CRITICAL/HIGH pendente.

```markdown
### Fase 1 — Análise
- [x] Linguagem detectada corretamente
- [x] Framework detectado corretamente
- [x] Domínio da aplicação descrito corretamente
- [x] Número de arquivos analisados condiz com a realidade

### Fase 2 — Auditoria
- [x] Relatório segue o template definido nos arquivos de referência
- [x] Cada finding tem arquivo e linhas exatos
- [x] Findings ordenados por severidade (CRITICAL → LOW)
- [x] Mínimo de 5 findings identificados
- [x] Detecção de APIs deprecated incluída (se aplicável)
- [x] Skill pausa e pede confirmação antes da Fase 3

### Fase 3 — Refatoração
- [x] Estrutura de diretórios segue padrão MVC
- [x] Configuração extraída para módulo de config (sem hardcoded)
- [x] Models criados para abstrair dados
- [x] Views/Routes separadas para visualização ou roteamento
- [x] Controllers concentram o fluxo da aplicação
- [x] Error handling centralizado
- [x] Entry point claro
- [x] Aplicação inicia sem erros
- [x] Endpoints originais respondem corretamente
```

O checklist vale para os três projetos. Como foi conferido (não confiei só no que a skill declarou):

- **Fase 1 e 2:** comparei os números de arquivos e linhas e amostras de linhas citadas com o código original. Os relatórios são a saída da Fase 2 com **duas correções manuais**, feitas depois da execução: em `audit-project-2.md`, `api.http:11` virou `api.http:10`; em `audit-project-3.md`, o campo `File:` da AP-17 dizia "ver a seção APIs deprecated" e passou a listar os arquivos e linhas que a própria seção já trazia.
- **Fase 3, execução minha:** segui o README de cada projeto à risca, a partir de uma cópia limpa, em porta sorteada (logs abaixo).
- **Revisão independente:** um segundo agente (Opus), que recebeu só enunciado, relatórios e código, conferiu os 151 itens `Rnn.n` e as três matrizes de acesso, e atacou as aplicações. Veredito: aprova, nenhum item reprovado.

### Logs das aplicações refatoradas

Saída resumida da minha verificação (`GET` completos cortados; senhas de teste descartáveis):

```text
code-smells-project
GET /produtos                      -> 200
GET /usuarios (anônimo)            -> 401 Autenticação necessária
GET /usuarios (admin)              -> 200
login com senha antiga admin123    -> 401 Email ou senha inválidos
POST /admin/query                  -> 410 Execução de SQL arbitrário foi removida
DELETE /produtos/1 (anônimo)       -> 401
POST /usuarios tipo=admin          -> 201 (cria cliente; `tipo` é ignorado)
POST /pedidos qtd negativa         -> 400
GET /relatorios/vendas (admin)     -> 200
literais antigos no código: 0 | avisos de deprecation: 0 | porta liberada

task-manager-api
GET /tasks (anônimo)               -> 401 Autenticação necessária
DELETE /tasks/1 (anônimo)          -> 401
GET /tasks (admin)                 -> 200
login com senha antiga 1234        -> 401 Credenciais inválidas
POST /users role=admin (anônimo)   -> 403 Só um admin pode atribuir este papel
POST /tasks título curto           -> 400
GET /reports/summary (admin)       -> 200
literais antigos no código: 0 | avisos de deprecation: 0 | porta liberada

ecommerce-api-legacy
GET /api/admin/financial-report (anônimo)  -> 401 Não autenticado
DELETE /api/users/1 (anônimo)              -> 401
login admin com senha 123                  -> 401 Credenciais inválidas
GET financial-report (admin)               -> 200
POST checkout (cartão 4...)                -> 200 {"msg":"Sucesso","enrollment_id":2}
POST checkout (cartão 5...)                -> 400 Pagamento recusado
POST checkout card numérico                -> 400
10 checkouts paralelos                     -> 10 x 200
literais antigos no código: 0 | avisos de deprecation: 0 | porta liberada
```

### Observações por stack

- **Python/Flask:** a skill detectou `datetime.utcnow()`, `Model.query.get()` e `Query.get` no `task-manager-api` (AP-17) e os trocou por equivalentes sem aviso de deprecation. O `code-smells-project` usa `sqlite3` direto; ali o foco foi SQL parametrizado, hash de senha (werkzeug/scrypt) e transação.
- **Node/Express:** o projeto cabe em três arquivos, então o trabalho foi dividir a classe única (`AppManager`) em camadas. Callbacks aninhados viraram `async/await`; o token assinado usa HMAC do módulo `crypto`, sem dependência nova. O `ecommerce-api-legacy` não ganhou dependência nova. O `npm audit` do `package-lock.json` original já mostrava 17 vulnerabilidades na árvore do `sqlite3`; continuam as mesmas e não foram tratadas. No `task-manager-api` a skill tirou do `requirements.txt` três pacotes que ninguém importava (`marshmallow`, `requests`, `python-dotenv`).
- **Projeto já parcialmente organizado** (`task-manager-api`): o relatório identificou que `services/` não era importado por ninguém e que a organização era só aparente, em vez de aceitar a estrutura existente.
- **Custo das rodadas finais (Sonnet):** auditorias de US$ 0,23 a 0,34 cada; refatorações de US$ 0,84 a 1,44 cada.

### Limitações conhecidas

- `code-smells-project`: `GET /produtos/busca?preco_max=0` devolve o catálogo inteiro (`models/produto_model.py:28-33`, `if preco_max:` trata 0 como ausente). Já era assim no original e não está no relatório.
- `code-smells-project`: um `loja.db` criado pela versão original mantém `admin123` como senha do admin (a skill não migra dados existentes). Apague o arquivo para recriar o banco.
- `ecommerce-api-legacy`: `DELETE /api/users/:id` nunca chega a 200 com os dados do seed, porque toda conta tem matrícula e a única conta admin é o último admin. É consequência de duas recomendações juntas (não apagar usuário com histórico e proteger o último admin); documentada na saída da Fase 3.
- `ecommerce-api-legacy`: rota inexistente responde HTML (padrão do Express, como no original).
- Não verificado: instalação das dependências Python do zero, Python 3.9 (testei com 3.12; no 3.9 só passou `compileall`), corrida na rebaixa do último admin e expiração de token no `task-manager-api`, e rollback do checkout no meio de uma falha no `ecommerce-api-legacy`.

## Como Executar

### Pré-requisitos

- [Claude Code](https://claude.com/claude-code) instalado e autenticado (testado com a versão 2.1.351).
- Python 3.12 e Node.js (testado com 26.x; o manifesto do projeto não fixa versão).
- Dependências de cada projeto instaladas (`pip install -r requirements.txt` ou `npm install`).

### Rodar a skill

```bash
cd code-smells-project   # ou ecommerce-api-legacy, task-manager-api
claude "/refactor-arch"
```

A skill roda as Fases 1 e 2 e pergunta `Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]`. Responda `y` para refatorar. Para repetir a execução, use uma cópia limpa do projeto original (o commit `6d1ce62` tem os três projetos originais).

### Rodar os projetos refatorados

As aplicações **leem variáveis de ambiente e não carregam `.env` sozinhas**. Sem a senha do admin, a aplicação sobe sem conta admin; sem `SECRET_KEY`/`TOKEN_SECRET`, usa uma chave aleatória por execução.

```bash
# code-smells-project (porta padrão 5000)
cd code-smells-project && pip install -r requirements.txt
cp .env.example .env   # preencha ADMIN_PASSWORD, SEED_USER_PASSWORD, SECRET_KEY
set -a; . ./.env; set +a && python app.py
# login: POST /login {"email":"admin@loja.com","senha":"..."}

# task-manager-api (porta padrão 5000)
cd task-manager-api && pip install -r requirements.txt
cp .env.example .env   # preencha SEED_ADMIN_PASSWORD, SEED_USER_PASSWORD, SEED_MANAGER_PASSWORD, SECRET_KEY
set -a; . ./.env; set +a && python seed.py && python app.py   # seed.py apaga os dados
# login: POST /login {"email":"joao@email.com","password":"..."}

# ecommerce-api-legacy (porta padrão 3000)
cd ecommerce-api-legacy && npm install
export TOKEN_SECRET=... ADMIN_EMAIL=... ADMIN_PASSWORD=... SEED_USER_PASSWORD=...
npm start
# login: POST /api/login {"eml":"...","pwd":"..."}   (nomes de campo do original)
```

O `README.md` de cada projeto traz a lista completa de variáveis e rotas. Use sempre uma porta livre em `PORT`: a porta padrão pode já estar ocupada por outro serviço seu.

### Como validar

1. Suba o app e confira que ele inicia sem erro nem aviso de deprecation.
2. Chame uma rota protegida sem token (esperado 401) e com o token do admin (esperado 200).
3. Tente entrar com a senha antiga do original (esperado 401).
4. Rode `grep -rn` pelos literais antigos (senhas e chaves do código original): não deve haver ocorrência.
5. Compare com `reports/audit-project-N.md`: cada recomendação `Rnn.n` deve estar atendida.
