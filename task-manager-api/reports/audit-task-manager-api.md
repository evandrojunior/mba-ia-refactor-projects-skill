# PHASE 1: PROJECT ANALYSIS

Project Name: `task-manager-api`
Language:     Python (runtime 3.9.6, LibreSSL 2.8.3 — verificado localmente)
Framework:    Flask 3.0.0
Key Deps:     `flask==3.0.0`, `flask-sqlalchemy==3.1.1`, `flask-cors==4.0.0`
              Declares, mas NUNCA usa: `marshmallow==3.20.1`, `requests==2.31.0`;
              `python-dotenv==1.0.0` está declarado, porém `load_dotenv()` nunca é
              chamado em `app.py`, então é igualmente ineficaz.
Database:     SQLite (`tasks.db`) via Flask-SQLAlchemy ORM
Domain:       Gerenciamento de tarefas (Tasks, Users, Categories) + relatórios/
              notificações e login
Endpoints:    `/tasks`, `/tasks/<id>`, `/tasks/search`, `/tasks/stats`,
              `/users`, `/users/<id>`, `/users/<id>/tasks`, `/login`,
              `/categories`, `/reports/summary`, `/reports/user/<id>`,
              mais `/` e `/health`
Pattern:      **Parcialmente camadas, porém quebrado** — existiam `models/`,
              `routes/`, `services/` e `utils/`, mas os blueprints `routes/*`
              funcionavam como **God Controllers** (`task_routes.py` 299 linhas,
              `report_routes.py` 223, `user_routes.py` 211) que embutiam consultas
              ORM, validação, hashing, regras de negócio e `commit()` diretamente
              nas views. Não há `config/`, `controllers/` nem `middlewares/`, nem
              tratamento centralizado de erros, nem autenticação real.
Files:        15 arquivos-fonte Python | 1158 LOC (contado via `wc -l`)

> Metodologia: as Phases 1 e 2 foram **executadas de fato** sobre a fonte
> original do projeto (estado pré-refatoração, recuperado de
> `git HEAD:task-manager-api/...`). Cada achado abaixo cita o caminho relativo e
> a(s) linha(s) exata(s) do arquivo original, verificado(s) com `grep -n`.

---

# ARCHITECTURE AUDIT REPORT

Project:  task-manager-api
Date:     2026-12-02
Stack:    Python 3.9 / Flask 3.0.0 / Flask-SQLAlchemy / SQLite
Files:    15 analisados | 1158 linhas de código

## Summary

| Severity | Count |
|----------|-------|
| CRITICAL | 4 |
| HIGH     | 4 |
| MEDIUM   | 4 |
| LOW      | 3 |
| **Total**| **15** |

## Findings

### [CRITICAL] Segredo e URI de Banco Hardcodados no Código (`AP-CRIT-02`)
File: `app.py:11`, `app.py:13` (agravado em `app.py:34`)
Description: `app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tasks.db'`
(linha 11) e `app.config['SECRET_KEY'] = 'super-secret-key-123'` (linha 13) são
valores literais no código-fonte; nada lê variáveis de ambiente. O `app.run()` em
linha 34 ainda liga `debug=True` em `host='0.0.0.0'`, expondo o debugger
interativo (Werkzeug) de forma pública.
Impact: Qualquer pessoa com acesso ao repositório conhece o `SECRET_KEY` e o
caminho do banco; em produção `debug=True` permite execução remota de código via
o debugger interativo. A aplicação não é configurável por ambiente.
Recommendation: Carregar toda configuração de ambiente via módulo `config/` com
padrões de desenvolvimento seguros e um `.env.example`; desativar `debug`/`0.0.0.0`
em produção; nunca hardcodar segredos nem URIs de banco.

### [CRITICAL] Credenciais SMTP Hardcodadas (`AP-CRIT-02`)
File: `services/notification_service.py:7-10`
Description: `NotificationService.__init__` fixa `'smtp.gmail.com'` (linha 7),
porta `587` (linha 8), usuário `'taskmanager@gmail.com'` (linha 9) e senha
`'senha123'` (linha 10). As mesmas credenciais são usadas em
`server.login(...)` na linha 17.
Impact: Credenciais de e-mail commitadas em texto puro, reutilizáveis por
qualquer pessoa que leia o código.
Recommendation: Ler host/porta/usuário/senha de SMTP de variáveis de ambiente;
quando ausentes, ignorar o envio graciosamente (log em vez de falhar).

### [CRITICAL] Ausência de Autenticação em Endpoints Destrutivos/Admin + Escalação de Privilégio + Token Falsificado (`AP-CRIT-03`)
File: `routes/user_routes.py:42-90` (`POST /users` aceitando `role` sem auth); `routes/user_routes.py:92-132` (`PUT /users/<id>` aceitando `role` sem auth); `routes/user_routes.py:135` (`DELETE /users/<id>`); `routes/user_routes.py:186` + `routes/user_routes.py:210` (`/login`); `routes/report_routes.py:191` (`PUT /categories/<id>`); `routes/report_routes.py:212` (`DELETE /categories/<id>`)
Description: A criação de usuários (`create_user`, linhas 42-90) e a atualização (`update_user`, linhas 92-132) **não exigem autenticação** e ainda **aceitam `role` arbitrário no corpo JSON** (`user.role = role` / `data['role']`), permitindo que qualquer anônimo crie ou promova um `admin`. Somado a isso, a exclusão de usuário (`delete_user`, linha 135) e a atualização/exclusão de categorias (`update_category` linha 191, `delete_category` linha 212) **não possuem nenhuma verificação de autenticação ou de papel**. Além disso, `/login` (linha 186) emite o token previsível `'fake-jwt-token-' + str(user.id)` (linha 210) — trivialmente falsificável — e não existe nenhum middleware de verificação de token em todo o projeto (consulta `grep` por `verify_token`/`Authorization`/`Bearer` retornou vazio).
Impact: Qualquer ator não autenticado pode criar um usuário `admin` via `POST /users` (ou promover um usuário via `PUT /users/<id>`), excluir qualquer usuário, alterar ou excluir categorias e forjar tokens de qualquer usuário apenas conhecendo o `id`. Perda de dados destrutiva e escalável.
Recommendation: Implementar assinatura/verificação real de token (HMAC/JWT com `SECRET_KEY` de ambiente) e middlewares de autenticação/autorização (`@requires_admin`) em **todas** as rotas destrutivas, administrativas e de gestão de usuários (`POST /users`, `PUT /users/<id>`, `DELETE /users/<id>`, `PUT /categories/<id>`, `DELETE /categories/<id>`), além de bloquear atribuição/alteração de `role` sem ator `admin` verificado (defense-in-depth no controller) e remover o token falso.

### [CRITICAL] Hash de Senha Vazado nas Respostas da API (`AP-CRIT-02`)
File: `models/user.py:16-22` (campo exposto em `models/user.py:21`)
Description: `User.to_dict()` inclui `'password': self.password` (linha 21),
então toda resposta que serializa um usuário (listagem, detalhe, `/login`,
`/users/<id>/tasks`) vazia o hash armazenado. O hash por si só é inseguro
(veja [HIGH] Insecure Password Hashing).
Impact: Exposição de credenciais em cada endpoint que retorna usuários, mesmo com
o algoritmo "corrigido" — o campo nunca deveria ser serializado.
Recommendation: Remover o campo `password` do `to_dict()`/DTO; nunca serializar
o hash em nenhuma resposta HTTP.

### [HIGH] Rotas Gordas / God Controllers (`AP-HIGH-02`)
File: `routes/task_routes.py` (299 linhas); `routes/report_routes.py` (223); `routes/user_routes.py` (211)
Description: Os três blueprints executam consultas ORM (`Task.query`,
`db.session.commit()`), validação de entrada, hashing, regras de negócio e
controle de transação diretamente dentro das funções de view. Ex.: `create_task`
(`task_routes.py:86-155`), `summary_report` (`report_routes.py:11-95`) e
`create_user` (`user_routes.py:43-91`) misturam tudo em uma única função.
Impact: Viola o Princípio da Responsabilidade Única e a separação MVC; as regras
de negócio não podem ser testadas sem subir um servidor HTTP e qualquer mudança
risca regressões em vários locais.
Recommendation: Manter as rotas finas (parse + delegação + serialização); mover a
orquestração para `controllers/` e as regras/agregações para `services/`/modelos.

### [HIGH] Sem Integridade Referencial / Força-FK Inativa (`AP-HIGH-04`)
File: `models/task.py:13-14` (FKs sem `ondelete`); `database.py:3` (sem `PRAGMA foreign_keys=ON`); `routes/report_routes.py:212-223` (`delete_category`)
Description: `Task.user_id`/`Task.category_id` são `ForeignKey` sem política
`ondelete` (linhas 13-14) e o SQLite tem `foreign_keys=OFF` por padrão;
`database.py` nunca habilita `PRAGMA foreign_keys=ON`. Assim, excluir uma
categoria (`delete_category`, linha 212) deixa tasks órfãs com `category_id`
pendurado.
Impact: Registros órfãos e relatórios inconsistentes após exclusão; ausência de
limpeza atômica/cascade.
Recommendation: Declarar `ondelete` (CASCADE para dono, SET NULL para categoria) e
habilitar `PRAGMA foreign_keys=ON` no `connect`; tratar cleanup de forma
transacional.

### [HIGH] Armazenamento de Senha Inseguro — MD5 Sem Sal (`AP-HIGH-01`)
File: `models/user.py:27-32`
Description: `set_password` grava `hashlib.md5(pwd.encode()).hexdigest()`
(linha 29) e `check_password` compara com `hashlib.md5(pwd.encode()).hexdigest()`
(linha 32). MD5 é quebrado, sem sal e não iterativo.
Impact: Comprometimento imediato de todas as credenciais em caso de vazamento do
banco ou ataque por rainbow-table/brute-force.
Recommendation: Usar KDF adaptativo com sal (`werkzeug.security`
`pbkdf2:sha256`/`generate_password_hash`+`check_password_hash`, ou
`hashlib.pbkdf2_hmac`/`scrypt`); `check_password_hash` detecta o método.

### [HIGH] Estado Mutável Global / Notificações Não-Persistidas (`AP-HIGH-03`)
File: `services/notification_service.py:6` (lista em memória) e `services/notification_service.py:31`; `database.py:3` (singleton de módulo)
Description: `NotificationService` mantém `self.notifications = []` (linha 6) e
apenda nela (linha 31) — estado mutável compartilhado e não-persistido que se
perde a cada restart. Somado ao singleton `db = SQLAlchemy()` de módulo
(`database.py:3`) sem `check_same_thread` configurado, o acoplamento global
dificita injeção de mock/DB de teste.
Impact: Condições de corrida e efeitos de lado ocultos; comportamento que
desaparece em produção (multi-restart/multi-worker) e impossibilidade de injetar
dependências.
Recommendation: Encapsular o estado em repositório/serviço injetado via
composição (Composition Root); persistir notificações ou descartar o estado em
memória; gerenciar a conexão de DB por contexto de aplicação.

### [MEDIUM] Garrafa de N+1 (`AP-MED-01`)
File: `routes/task_routes.py:42,51`; `routes/report_routes.py:55-56`, `routes/report_routes.py:161-163`
Description: `get_tasks` chama `User.query.get(t.user_id)` (linha 42) e
`Category.query.get(t.category_id)` (linha 51) **uma vez por task**. O
`summary_report` faz `for u in users:` (linha 55) com
`Task.query.filter_by(user_id=u.id).all()` (linha 56) por usuário, e
`get_categories` faz `Task.query.filter_by(category_id=c.id).count()` (linha 163)
por categoria.
Impact: Número de consultas cresce linear/quadraticamente (O(N×M)); latência e
exaustão de conexões sob carga.
Recommendation: Carregar com eager/batch (`joinedload`/`subqueryload`) e
agregar contagens com `GROUP BY`/`IN (...)`.

### [MEDIUM] APIs Depreciadas / Padrões Legados (`AP-MED-02`)
File: `models/task.py:15,16,52`; `routes/task_routes.py:31,72,215,285`; `routes/report_routes.py:35,42,45,71,133`; `routes/user_routes.py:172`; `services/notification_service.py:35`; `utils/helpers.py:38`; `seed.py` (5 usos de `utcnow`); API legada `Model.query.get()` em `routes/task_routes.py:42,51,117,122,188,195` e `routes/user_routes.py:36,45,100,136,170,188`
Description: Uso extensivo de `datetime.utcnow()` (depreciado a partir do Python
3.12) e da API legada `Model.query.get()`/`.query` (depreciada no SQLAlchemy
2.0), além de `type(x) == list` (ver [LOW]).
Impact: Avisos de depreciação em runtime; quebra em upgrades de runtime; API de
consulta legada sendo descontinuada.
Recommendation: Substituir por `db.session.get(Model, id)` e um helper de UTC
nativo (`datetime.now(timezone.utc)`), mantendo comparação aware/naive
consistente.

### [MEDIUM] Erros Engolidos & Log Não-estruturado (`AP-MED-03`)
File: `utils/helpers.py:46,49,88`; `routes/task_routes.py:62,137,151,204,221,236`; `routes/user_routes.py:87,130,149,189`; `routes/report_routes.py:186,207,221`; `services/notification_service.py:23`; `print()` em `routes/task_routes.py:149,153,219,234`, `routes/user_routes.py:83,89,147`, `utils/helpers.py:39,41`, `services/notification_service.py:21,24`
Description: Blocos `except:` nulos espalhados (helpers.py 46/49/88;
task_routes.py 62/137/204/236; user_routes.py 130/149; report_routes.py
186/207/221) engolem a causa do erro; o `log_action` e as rotas usam `print()`
em vez de logging estruturado; o `notification_service` imprime em stdout.
Impact: Falhas mascaradas, nenhum log estruturado e fluxo de controle que pode
esconder erros reais.
Recommendation: Usar o módulo `logging`; capturar exceções específicas;
centralizar o tratamento de erros em middleware/`errorhandler` tipado.

### [MEDIUM] Duplicação de Código & Camada de Validação Ausente (`AP-MED-04`)
File: lógica `is_overdue` duplicada em `models/task.py:48-58`, `routes/task_routes.py:27-40`, `routes/task_routes.py:68-80`, `routes/task_routes.py:283-288`, `routes/user_routes.py:168-180`, `routes/report_routes.py:33-44`, `routes/report_routes.py:131-136`; regex de e-mail duplicada em `routes/user_routes.py:61`, `routes/user_routes.py:106` e `utils/helpers.py:19-22`
Description: O cálculo de "atrasado" e as validações de status/prioridade/título
aparecem em múltiplos locais, e a regex de e-mail está em 3 lugares. Além disso,
`request.get_json()` (task_routes.py:87,162; user_routes.py:44,98,187;
report_routes.py:169,196) é chamado **sem `silent=True`**, então corpo não-JSON
retorna `None` e `data.get(...)` gera `TypeError` → 500.
Impact: Viola DRY; as regras de validação divergem entre cópias e payloads
malformados disparam 500.
Recommendation: Centralizar `is_overdue()` no modelo, extrair validadores/regex
compartilhados e tratar corpo ausente/malformado de forma uniforme
(`get_json(silent=True)`).

### [LOW] Código Morto / Imports e Dependências Não Usados (`AP-LOW-03`)
File: `routes/task_routes.py:7` (`import json, os, sys, time`); `routes/user_routes.py:6` (`import hashlib, json, re` — `hashlib`/`json` não usados); `utils/helpers.py:3-7` (`os, json, sys, math, hashlib` sem uso; `generate_id` órfana em `utils/helpers.py:31-33`); `requirements.txt` (`marshmallow`, `requests` não importados; `python-dotenv` nunca carregado)
Description: Diversos imports nunca são usados; `utils/helpers.py` é em grande
parte órfana; `marshmallow`/`requests` são declarados, mas não importados, e
`python-dotenv` é declarado, porém `load_dotenv()` nunca é chamado.
Impact: Ruído, maior superfície de instalação e confusão sobre as dependências
reais.
Recommendation: Remover imports/modules/dependências não usados; conectar
(`python-dotenv`) ou excluir os demais.

### [LOW] Nomeação Pobre / Identificadores Obscuras (`AP-LOW-02`)
File: `routes/report_routes.py:24-28` (`p1..p5`), `routes/report_routes.py:55,59` (`u`,`t`), `routes/report_routes.py:161` (`c`); `routes/task_routes.py:16,268,283` (`t`); `routes/user_routes.py:11,170` (`u`,`t`); `seed.py` (`td`)
Description: Variáveis de laço de uma letra e nomes genéricos reduzem a
legibilidade.
Impact: Maior carga cognitiva; edições propensas a erro.
Recommendation: Usar nomes de domínio descrittivos (`user`, `task`, `category`,
`priority`) mantendo compatibilidade da API externa.

### [LOW] Anti-padronagem `type(x) == list` (`AP-MED-02`/`AP-LOW-01`)
File: `utils/helpers.py:103`; `routes/task_routes.py:141`; `routes/task_routes.py:210`
Description: Uso de `if type(tags) == list` em vez de `isinstance(tags, list)`.
Impact: Falha para subclasses; verificação frágil.
Recommendation: Usar `isinstance(tags, list)`.

---

# Totals

| Severity | Count |
|----------|-------|
| CRITICAL | 4 |
| HIGH     | 4 |
| MEDIUM   | 4 |
| LOW      | 3 |
| **Total**| **15** |

Mapeamento de cobertura do catálogo:
- CRITICAL: `AP-CRIT-02` (×2: segredo/URI e SMTP), `AP-CRIT-03` (auth + token
  falso), `AP-CRIT-02` (hash vazado).
- HIGH: `AP-HIGH-02` (God Controllers), `AP-HIGH-04` (integridade referencial),
  `AP-HIGH-01` (MD5), `AP-HIGH-03` (estado mutável global).
- MEDIUM: `AP-MED-01` (N+1), `AP-MED-02` (APIs legadas), `AP-MED-03`
  (erros/logs), `AP-MED-04` (duplicação/validação).
- LOW: `AP-LOW-03` (código morto/deps), `AP-LOW-02` (nomeação),
  `AP-MED-02`/`AP-LOW-01` (`type()==list`).

> Observação: este é o relatório oficial das **Phases 1 e 2**. As Phases 3
> (refatoração MVC) já foram concluídas neste projeto; a árvore resultante e os
> resultados de validação ficam documentados no histórico de refatoração do
> repositório. Este documento registra os achados no estado **pré-refatoração**,
> que é o momento em que a Phase 2 é formalmente executada no fluxo do skill.
