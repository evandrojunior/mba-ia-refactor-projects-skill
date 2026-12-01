# Relatório de Auditoria de Arquitetura e Segurança
## Projeto: `code-smells-project` (desafio `refactor-arch`)

> Gerado pela skill `refactor-arch`. Fases 1 e 2 (análise + auditoria) — leitura somente.
> Nenhuma fonte foi alterada. Persistido a pedido do usuário.

---

```text
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      Python 3.9.6 (venv `.venv/` com Flask/Werkzeug instalados)
Framework:     Flask 3.1.1 + flask-cors 5.0.1 (declares) + werkzeug (transitivo, usado direto)
Dependencies:  flask==3.1.1, flask-cors==5.0.1. OBS: `werkzeug.security` é usado
               diretamente em services/security_service.py:16 mas NÃO está em
               requirements.txt (depende do transitivo do Flask) — dependência direta não declarada.
Domain:        API de E-commerce ("Loja"): produtos, usuários, pedidos (com itens) e
               relatório de vendas. Endpoints: /produtos(+busca), /usuarios, /login,
               /pedidos(+status), /relatorios/vendas, /admin/reset-db, /admin/query, /health.
Architecture:  METADADO INCONSISTENTE / MIGRAÇÃO PARCIAL. Duas camadas coexistem:
               (A) MONOLITO LEGADO (o que o app.py REALMENTE usa): app.py + controllers.py
               (fat controllers) + models.py (god module de dados) + database.py (singleton
               global mutável de conexão). Tudo com SQL por concatenação e senhas em texto
               plano. (B) CAMADA NOVA MVC/parcial (ESCRITA MAS NÃO CONECTADA):
               database/db.py (conexão por request via `g`, FK ON, senhas hash),
               config/settings.py (config por env), middlewares/{errors,error_handler,auth}.py
               (erros centralizados + guardas HMAC), services/{security,validation,notification}_service.py.
               NENHUM destes módulos novos é importado por app.py/controllers.py.
               PERFIL: "Partially Layered / Incomplete MVC" + "half-migration broken".
               IMPORTANTE: o entrypoint ativo NÃO BOTA — `database/` (pacote, __init__.py vazio)
               SOMBREA `database.py`, e `from database import get_db` (app.py:4,
               controllers.py:3, models.py:1) levanta `ImportError` (confirmado em teste).
Source files:  12 arquivos Python substantivos (~1.376 LOC) + 4 `__init__.py` vazios (0 LOC)
               + requirements.txt (2) + README.md (12) = ~1.390 linhas no total.
DB tables:     produtos, usuarios, pedidos, itens_pedido (SQLite `loja.db`;
               schema legado SEM FOREIGN KEY; schema novo em database/db.py COM FK + cascade)
================================
```

---

```text
================================
ARCHITECTURE AUDIT REPORT
================================
Project: code-smells-project
Stack:   Python 3.9 / Flask 3.1
Files:   12 analisados | ~1.376 LOC de Python

## Summary
CRITICAL: 5 | HIGH: 7 | MEDIUM: 6 | LOW: 5

## Findings

### [CRITICAL] Execução de SQL arbitrário sem autenticação
File: app.py:59-78 (executar_query / POST /admin/query) e app.py:47-57 (reset_database / POST /admin/reset-db)
Description: O endpoint POST /admin/query pega `dados.get("sql", "")` do corpo do request
             e executa diretamente `cursor.execute(query)` (linha 69) com zero autenticação.
             Qualquer atacante pode rodar qualquer DDL/DML (ex.: `DELETE FROM usuarios`);
             a verificação `query.strip().upper().startswith("SELECT")` (linha 70) é trivialmente
             bypassável (ex.: `SELECT ...; DROP TABLE ...`). /admin/reset-db apaga TODAS as
             tabelas (linhas 51-54) sem guarda.
Impact:     Remote Code/SQL Execution total + exclusão de todos os dados. Risco máximo.
Recommendation: Remover /admin/query. Se for manter um "health/reset" de admin, protegê-lo com
                a guarda `require_admin` (middlewares/auth.py) e restringir a ações paramétradas
                fixas — nunca executar SQL livre do cliente.

### [CRITICAL] SQL Injection em toda a camada de dados (legada)
File: models.py:28, 48-49, 58-60, 68, 109-110, 126-128, 140, 148-150, 155, 158-160, 163-165, 174, 188, 192, 206, 220, 224, 280, 291-297
Description: Quase todas as queries são montadas por concatenação de string com entrada do
             usuário: ex.: get_produto_por_id `"WHERE id = " + str(id)` (28); criar_produto
             INSERT com `'"+nome+"'` (48-49); login_usuario `"WHERE email = '"+email+"' AND
             senha = '"+senha+"'"` (109-110 — permite bypass de login com `' OR '1'='1`);
             buscar_produtos monta `LIKE '%"+termo+"%'` (291-292) e `categoria = '"+categoria+"'"` (293).
Impact:     Injeção SQL em CRUD, login e busca — leitura/gravação/exclusão arbitrária de dados e
            contorno de autenticação.
Recommendation: Migrar 100% para parâmetros `?` (ex.: `WHERE id = ?`); a camada nova
                (database/db.py) já usa placeholders corretos — reaproveitar.

### [CRITICAL] Senhas em texto plano: armazenamento, comparação e vazamento na API
File: database.py:75-83 (seed com "admin123","123456","senha123"); models.py:83 e 99 (serializa `senha` nas respostas); models.py:109-110 (compara `senha` em texto plano no SQL)
Description: As senhas são gravadas em texto plano (seed, database.py:75-83) e expostas de volta
             aos clientes: get_todos_usuarios (83) e get_usuario_por_id (99) colocam
             `row["senha"]` no dicionário retornado. O login compara a senha crua no SQL (109-110).
Impact:     Exposição de credenciais de todos os usuários por GET /usuarios e /usuarios/<id>;
            violação de qualquer senha já comprometida.
Recommendation: Armazenar hash adaptativo (werkzeug `generate_password_hash`/`check_password_hash`,
                já disponível em services/security_service.py:19-34) e NUNCA serializar `senha`
                em DTO/resposta (model.to_dict()).

### [CRITICAL] Chave de segredo hardcoded e vazada em endpoint
File: app.py:7 (`SECRET_KEY = "minha-chave-super-secreta-123"`) e app.py:289 (`"secret_key": "minha-chave-super-secreta-123"` no /health)
Description: A chave secreta é hardcoded no código (7) e ainda é retornada pelo endpoint
             /health (controllers.py:264-290, linha 289), além de `db_path` e `debug`.
Impact:     Comprometimento da sessão/token e metadados de infraestrutura a qualquer chamador de /health.
Recommendation: Carregar `SECRET_KEY` de variável de ambiente (config/settings.py:25 já faz isso);
                remover `secret_key`/`db_path`/`debug` da resposta de /health.

### [CRITICAL] Build quebrado: pacote `database/` sombra `database.py` (entrypoint não importa)
File: database/__init__.py (0 bytes); app.py:4; controllers.py:3; models.py:1
Description: Existe simultaneamente o módulo `database.py` e o pacote `database/` (com
             `__init__.py` VAZIO e `db.py` definindo `get_db`). O pacote tem precedência; como
             `database/__init__.py` não reexporta `get_db`, `from database import get_db`
             (app.py:4, controllers.py:3, models.py:1) lança `ImportError` — CONFIRMADO por
             execução: `ImportError: cannot import name 'get_db' from 'database' .../database/__init__.py`.
Impact:     O app NÃO BOTA no estado atual; nenhuma rota atende. Risco de deploy falho.
Recommendation: Definir uma fonte de dados única: ou reexportar `get_db` em `database/__init__.py`
                a partir de `database/db.py` (recomendado — a camada nova é a correta), ou remover
                a duplicação. Reconciliar legado e camada nova.

### [HIGH] DEBUG ativo + Werkzeug debugger em todas as interfaces
File: app.py:8 (`DEBUG = True`) e app.py:88 (`app.run(host="0.0.0.0", port=5000, debug=True)`)
Description: Debug habilitado e binding em 0.0.0.0. O debugger do Werkzeug permite execução de
             código remoto via PIN; em rede expõe todo o host.
Impact:     RCE pelo debugger; exposição de host.
Recommendation: DEBUG via env (config/settings.py:26 `FLASK_DEBUG`), host 127.0.0.1 por padrão
                (settings.py:27), e não expor em produção.

### [HIGH] CORS sem restrição (wildcard "*")
File: app.py:9 (`CORS(app)` — sem `origins`, padrão "*")
Description: Permite qualquer origem acessar a API (incluindo endpoints destrutivos do item CRITICAL).
Impact:     Amplia o alcance de ataques cross-origin contra endpoints sensíveis.
Recommendation: Restringir `origins` via `CORS_ORIGINS` (config/settings.py:34 já provê a lista).

### [HIGH] Endpoints de leitura/destruição sem autenticação/autorização
File: app.py:18-19 (GET /usuarios, /usuarios/<id>); app.py:47-57 (POST /admin/reset-db)
Description: Listagem de usuários (com senhas — ver CRITICAL) e reset de banco são públicos.
Impact:     Enumeração de usuários/credenciais e exclusão de dados por qualquer cliente.
Recommendation: Proteger /usuarios e /admin/* com `require_admin`/`current_user`
                (middlewares/auth.py:24-39); /usuarios deve excluir a senha do DTO.

### [HIGH] N+1 queries na montagem de pedidos
File: models.py:171-201 (get_pedidos_usuario) e models.py:203-233 (get_todos_pedidos)
Description: Para cada pedido, 1 query de itens; para cada item, mais 1 query do nome do produto
             (linhas 187-193 e 219-231). Resultado em O(pedidos × itens) queries.
Impact:     Degradação severa de latência/CPU com o volume; escalabilidade.
Recommendation: JOIN `itens_pedido`/`produtos` em uma query, ou batch load por IDs (eager).

### [HIGH] Singleton global mutável e thread-unsafe de conexão
File: database.py:4 (`db_connection = None`) e database.py:9-10 (`global db_connection` + `check_same_thread=False`)
Description: Conexão única global compartilhada por todos os threads/requests; `check_same_thread=False`
             mascara problemas de concorrência.
Impact:     Corrida de estado, conexões "vazadas" e instabilidade sob concorrência.
Recommendation: Conexão por request via `flask.g` + `teardown_appcontext` — já implementado em
                database/db.py:101-113; adotar.

### [HIGH] Fat controllers misturando HTTP + regra + dados + logging
File: controllers.py:24-62 (criar_produto: validação + allowlist de categoria na linha 52 + DB);
       controllers.py:264-290 (health_check: acesso direto a cursor do DB);
       controllers.py:188-216, 237-255 (chamada a "notificações" via print)
Description: Os handlers fazem validação de negócio, consultas de banco (health_check), regras
             (status, categoria) e efeitos colaterais. Viola o princípio de responsabilidade única
             e a fronteira de camada MVC.
Impact:     Baixa testabilidade, acoplamento e manutenção difícil.
Recommendation: Mover validação p/ services/validation_service.py, regras/agregação p/ services,
                e DB p/ models; controller só orquestra e serializa.

### [HIGH] Exceções engolidas vazando detalhes internos ao cliente
File: controllers.py:10-12, 21-22, 60-62, 95-96, 108-109, 125-126, 133-134, 143-144, 164-165, 185-186, 218-220, 226-227, 234-235, 254-255, 261-262, 291-292; app.py:77-78
Description: Todo handler faz `except Exception as e: ... jsonify({"erro": str(e)}), 500`, expondo
             mensagens de erro (incluindo erros de SQL) ao cliente.
Impact:     Vazamento de informações de infraestrutura e SQL injection confirmável.
Recommendation: Handler de erro centralizado (middlewares/error_handler.py) que loga o detalhe e
                responde mensagem genérica.

### [MEDIUM] Migração parcial: camada MVC nova escrita mas não conectada; camada de dados duplicada
File: database/db.py (144 LOC), config/settings.py, middlewares/{errors,error_handler,auth}.py, services/{security,validation,notification}_service.py — NENHUM importado por app.py/controllers.py; database.py (legado, sombreado)
Description: Toda a camada nova (conexão por request, hashing, tokens HMAC, validadores, notificações
             estruturadas, erros centralizados) existe, porém o app wiring continua no legado.
             `database.py` e `database/db.py` definem schema+seed duplicados.
Impact:     Código morto/confuso, dois "múldulos de verdade" e risco de drift.
Recommendation: Conectar o app.py/controllers.py à camada nova (recomendação do item CRITICAL #5)
                e remover a camada de dados legada depois de migrar imports.

### [MEDIUM] Validação duplicada e INCONSISTENTE entre create e update
File: controllers.py:24-62 (criar_produto) vs controllers.py:64-96 (atualizar_produto)
Description: `criar_produto` valida categoria (52-54) e tamanho do nome (47-50); `atualizar_produto`
             NÃO valida nem categoria nem tamanho do nome. Regras duplicadas e divergentes.
Impact:     Dados inconsistentes (ex.: categoria inválida aceitável no update).
Recommendation: Reaproveitar `validate_produto` (services/validation_service.py:23) em ambos.

### [MEDIUM] Números mágicos / constantes de negócio espalhadas
File: controllers.py:52 (lista de categorias), controllers.py:242 (lista de status); models.py:257-262 (limiares 10000/5000/1000 e frações 0.1/0.05/0.02)
Description: Regras de negócio hardcoded em vez de const central.
Impact:     Manutenção fragmentada; difícil de auditar/treinar.
Recommendation: Centralizar em config/settings.py (VALID_CATEGORIES, VALID_ORDER_STATUSES,
                DISCOUNT_TIERS, NOME_MIN/MAX_LEN já existem, linhas 39-62).

### [MEDIUM] Ausência de integridade referencial no schema legado
File: database.py:15-53 (CREATE TABLE sem FOREIGN KEY; sem ON DELETE CASCADE)
Description: `pedidos.usuario_id` e `itens_pedido.(pedido_id,produto_id)` não têm FK/cascade;
             `deletar_produto` (models.py:65-70) não limpa itens; `atualizar_status` (275-283)
             não verifica existência do pedido.
Impact:     Dados órfãos/incoerentes.
Recommendation: Adotar schema com FK+cascade (database/db.py:25-68 já provê) e transações.

### [MEDIUM] Multi-escrita sem transação/atomicidade
File: models.py:139-168 (criar_pedido: várias escritas + 1 commit; sem `with conn`/savepoint); app.py:51-55 (reset: 4 DELETEs + commit)
Description: Não há delimitação transacional explícita; falha parcial pode deixar estado inconsistente.
Impact:     Risco de inconsistência (ex.: item de pedido sem desconto de estoque correto).
Recommendation: Envolver as escritas em `with conn:` (commit/rollback atômico), como em
                database/db.py:140-143.

### [MEDIUM] Notificações "falsas" via print; efeito colateral de status não implementado
File: controllers.py:208-210 ("ENVIANDO EMAIL/SMS/PUSH" por print), 248-250 (print em vez de ação); services/notification_service.py (existente, não usado)
Description: As notificações são apenas `print`; o comentário "cancelado → devolver estoque"
             (linha 250) não faz nenhuma devolução.
Impact:     Sem observabilidade real e regra de negócio ausente.
Recommendation: Delegar a services/notification_service.py; implementar devolução de estoque em
                status "cancelado".

### [LOW] Import morto `sqlite3` em models.py
File: models.py:2
Description: `import sqlite3` nunca é usado (a conexão vem de `get_db`).
Impact:     Ruído; sugere que o módulo foi copiado do legado.
Recommendation: Remover.

### [LOW] Dependência direta não declarada (werkzeug)
File: services/security_service.py:16 (`from werkzeug.security import ...`); requirements.txt (só flask + flask-cors)
Description: `werkzeug` é usado diretamente mas só está presente como dependência transitiva do Flask.
Impact:     Quebra se o Flask parar de expor/alterar a API do werkzeug.
Recommendation: Declarar `Werkzeug` (ou `flask[security]`) em requirements.txt.

### [LOW] Coerção de tipo ausente → 500 em entrada inválida
File: controllers.py:118-121 (`float(preco_min/preco_max)` sem try) e controllers.py:188-216 (itens do pedido sem validação de int)
Description: Valores não numéricos em `preco_min/max` disparam exceção → 500 em vez de 400.
Impact:     Resposta 500 para entrada do usuário (deveria ser 400).
Recommendation: Usar `validate_busca`/`validate_pedido` (services/validation_service.py:109,153).

### [LOW] Re-query redundante do preço em criar_pedido
File: models.py:155 (`SELECT preco FROM produtos WHERE id = ...`) — o `produto` já foi buscado completo em models.py:140-141
Description: A segunda passada re-busca o preço do produto que já estava em memória.
Impact:     Query desnecessária (perf).
Recommendation: Reutilizar a linha já carregada (ou batch).

### [LOW] Falta de validação de formato de email e envelope de resposta inconsistente
File: controllers.py:146-162 (aceita qualquer string como email); controllers.py (misto de 200/201; campos "erro"/"sucesso"/"mensagem" não uniformes)
Description: Email sem validação; formatos de resposta divergentes entre handlers.
Impact:     Dados sujos e contrato de API instável.
Recommendation: Validar email; padronizar envelope (sucesso/dados/erro) via schemas.

================================
Total: 23 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```
