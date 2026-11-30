# Relatório de Auditoria — code-smells-project

```text
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      Python (interpretador local 3.15.2; sem versão fixada no projeto)
Framework:     Flask 3.1.1 (+ flask-cors 5.0.1)
Dependencies:  flask==3.1.1, flask-cors==5.0.1 (ambas usadas; nenhuma declarada sem uso)
Domain:        API de e-commerce ("API da Loja"). Entidades: produtos, usuários, pedidos e itens de pedido. Fluxos: CRUD e busca de produtos, cadastro e login de usuário, criação de pedido com baixa de estoque, atualização de status, relatório de vendas, health e rotas admin.
Architecture:  Monólito plano com 4 arquivos na raiz. `app.py` registra rotas e contém lógica de banco (`/admin/*`). `controllers.py` mistura validação, regra de negócio e notificações por `print`. `models.py` concentra todo o SQL por concatenação, o relatório com desconto e a serialização. `database.py` guarda uma conexão SQLite global, o schema e o seed. Sem `config/`, `services/`, `middlewares/` nem tratamento de erro centralizado.
Source files:  4 files analyzed (~780 lines of code)
DB tables:     produtos, usuarios, pedidos, itens_pedido (SQLite, arquivo `loja.db`)
================================
```

## Inventário de endpoints

| Método | Rota | Handler |
|---|---|---|
| GET | `/` | `index` |
| GET | `/health` | `health_check` |
| GET | `/produtos` | `listar_produtos` |
| GET | `/produtos/busca` | `buscar_produtos` |
| GET | `/produtos/<id>` | `buscar_produto` |
| POST | `/produtos` | `criar_produto` |
| PUT | `/produtos/<id>` | `atualizar_produto` |
| DELETE | `/produtos/<id>` | `deletar_produto` |
| GET | `/usuarios` | `listar_usuarios` |
| GET | `/usuarios/<id>` | `buscar_usuario` |
| POST | `/usuarios` | `criar_usuario` |
| POST | `/login` | `login` |
| POST | `/pedidos` | `criar_pedido` |
| GET | `/pedidos` | `listar_todos_pedidos` |
| GET | `/pedidos/usuario/<id>` | `listar_pedidos_usuario` |
| PUT | `/pedidos/<id>/status` | `atualizar_status_pedido` |
| GET | `/relatorios/vendas` | `relatorio_vendas` |
| POST | `/admin/reset-db` | `reset_database` |
| POST | `/admin/query` | `executar_query` |

```text
================================
ARCHITECTURE AUDIT REPORT
================================
Project: code-smells-project
Stack:   Python + Flask 3.1.1
Files:   4 analyzed | ~780 lines of code

## Summary
CRITICAL: 5 | HIGH: 4 | MEDIUM: 3 | LOW: 3
```

## Findings

### [CRITICAL] SQL Injection em todas as queries (concatenação de strings)
File: models.py:28, 48-50, 58-61, 68, 92, 110, 126-129, 140, 149-150, 155-166, 174, 188, 192, 220, 224, 280, 291-297
Description: Todas as queries são montadas com `"..." + str(var)` ou `"..." + texto + "..."` (`get_produto_por_id`, `criar_produto`, `atualizar_produto`, `login_usuario`, `criar_usuario`, `criar_pedido`, `atualizar_status_pedido`, `buscar_produtos`). Em `login_usuario` (linha 110), o payload `' OR '1'='1` autentica sem senha.
Impact: Comprometimento total do banco (leitura, adulteração e destruição de dados) e bypass de login.
Recommendation: Queries parametrizadas (`?`) em todo o model; converter e validar tipos antes do SQL.

### [CRITICAL] Endpoint de execução arbitrária de SQL
File: app.py:59-78
Description: `POST /admin/query` lê `dados.get("sql")` e executa direto, sem autenticação. Devolve `str(e)` (linha 78) e quebra com `AttributeError` se o body for nulo (linha 62).
Impact: Qualquer pessoa executa `DROP TABLE`, lê `usuarios` inteira ou altera preços e status.
Recommendation: Remover o endpoint (documentado na Fase 3).

### [CRITICAL] Segredo hardcoded, modo debug e vazamento de segredos e senhas nas respostas
File: app.py:7-8, 88; controllers.py:285-289; models.py:83, 99; database.py:5
Description: `SECRET_KEY` literal (app.py:7); `DEBUG=True` e `app.run(host="0.0.0.0", debug=True)` (app.py:8, 88); `/health` devolve `secret_key`, `db_path`, `debug`, `ambiente` (controllers.py:285-289); `GET /usuarios` e `GET /usuarios/<id>` devolvem `senha` (models.py:83, 99); caminho do banco fixo (database.py:5).
Impact: Chave vaza para qualquer cliente; debugger Werkzeug exposto permite execução remota de código; senhas legíveis via API.
Recommendation: `config/settings.py` lendo do ambiente (+ `.env.example`); `/health` só com status e contagens; serializadores sem `senha`.

### [CRITICAL] Rotas administrativas e destrutivas sem autenticação/autorização (e login sem token)
File: app.py:47-57, 59-78; controllers.py:128-134, 136-144, 98-109, 257-262, 180
Description: `POST /admin/reset-db` apaga 4 tabelas sem checagem; `DELETE /produtos/<id>`, `GET /usuarios`, `GET /relatorios/vendas`, `PUT /pedidos/<id>/status` sem guarda; `/login` não devolve token (controllers.py:180).
Impact: Qualquer ator anônimo apaga o banco, lê dados de clientes e o relatório financeiro e altera pedidos.
Recommendation: Token assinado em HMAC (stdlib) no `/login` e middlewares `require_auth`/`require_admin`.

### [CRITICAL] God Module: `models.py` e `controllers.py` concentram todos os domínios
File: models.py:1-314; controllers.py:1-292; app.py:47-78
Description: 314 + 292 linhas misturando SQL, serialização, regras de desconto, validação, notificações e parsing HTTP para 4 entidades; `app.py` mistura rotas com banco.
Impact: Acoplamento total; impossível testar ou alterar uma feature sem risco de regressão.
Recommendation: Decompor em `config/`, `database/`, `models/`, `controllers/`, `views/`, `services/`, `middlewares/` e composition root.

### [HIGH] Senhas em texto puro
File: database.py:75-79; models.py:110, 126-129; controllers.py:155-160
Description: Seed, cadastro e login usam senha em texto puro (`AND senha = '<texto>'`).
Impact: Vazamento do banco expõe todas as credenciais.
Recommendation: `werkzeug.security` (hash salgado); verificação em código; seed com hash.

### [HIGH] Regra de negócio e acesso a dados nas camadas erradas (fat controllers/entrypoint)
File: controllers.py:24-62, 64-96, 188-220, 237-255, 264-292; app.py:47-78; models.py:143-145, 256-262
Description: Controllers validam, disparam notificações por `print` (208-210, 248-250) e fazem SQL (`health_check`, 266-274); `app.py` executa SQL; model devolve dicts de erro HTTP (143, 145) e embute regra de desconto (256-262).
Impact: Viola SRP/MVC; lógica não reutilizável nem testável sem HTTP.
Recommendation: Rotas finas, controllers orquestram, regras em `services/`, models só persistem e levantam exceções de domínio.

### [HIGH] Estado global mutável e conexão SQLite singleton
File: database.py:4-5, 7-10
Description: `db_connection = None` global, `global db_connection`, `check_same_thread=False`; schema e seed rodam dentro de `get_db()`.
Impact: Corridas entre threads, impossível injetar mocks, efeitos colaterais em um getter.
Recommendation: Conexão por requisição (`flask.g` + `teardown_appcontext`); `init_db()` separado no composition root.

### [HIGH] Sem transações, sem integridade referencial e estoque inconsistente
File: models.py:133-169, 65-70, 275-283; database.py:36-53; controllers.py:249-250
Description: `criar_pedido` sem transação/rollback e com checagem de estoque separada do decremento; sem FKs; `deletar_produto` deixa `itens_pedido` órfãos; `usuario_id` não validado; cancelar só imprime "Devolver estoque"; `atualizar_status_pedido` não verifica existência.
Impact: Estoque e financeiro corrompidos; registros órfãos.
Recommendation: Transação atômica com UPDATE condicional de estoque; FKs + `PRAGMA foreign_keys=ON`; validar usuário/produto; devolver estoque ao cancelar; 404 para pedido inexistente.

### [MEDIUM] N+1 queries na listagem de pedidos e na criação de pedido
File: models.py:177-199, 209-231, 139-146, 154-166
Description: Por pedido uma query de itens e, por item, uma de produto; `criar_pedido` consulta `produtos` em loop duas vezes.
Impact: O(pedidos × itens) queries.
Recommendation: `JOIN` único e agrupamento em memória; buscar produtos em lote.

### [MEDIUM] Tratamento de erros disperso, `str(e)` exposto e logging com `print`
File: controllers.py:10-12, 21-22, 60-62, 95-96, 108-109, 125-126, 133-134, 143-144, 164-165, 185-186, 218-220, 226-227, 234-235, 254-255, 261-262, 291-292; app.py:56, 77-78, 83-86; controllers.py:8, 57, 106, 161, 179, 182, 208-210, 248-250
Description: `try/except Exception` repetido devolvendo `str(e)`; `print` como log, incluindo e-mails de login.
Impact: Vaza detalhes internos; erros de validação viram 500; sem logs estruturados.
Recommendation: `errorhandler` centralizado, exceções de domínio → 400/404/409, 500 genérico; módulo `logging` sem dados sensíveis.

### [MEDIUM] Validação ausente/inconsistente e duplicação de serialização
File: controllers.py:26-50 vs 66-90, 169-171, 239-240, 43-46, 118-121; app.py:61-62; models.py:12-21, 31-40, 304-313, 79-86, 95-102, 178-199, 211-231
Description: `get_json()` nulo acessado direto (login, status, query); regras de criar copiadas e divergentes em atualizar; `preco < 0` com não numérico gera 500; `float()` inválido gera 500; dict de produto construído 3×, usuário 2×, pedido 2×.
Impact: Regras divergem; payload malformado vira 500; mudanças exigem editar vários pontos.
Recommendation: Validadores reutilizáveis; `to_dict` por model; 400 para payload inválido.

### [LOW] Números e constantes mágicos
File: models.py:257-262; controllers.py:47-50, 52, 242, 285; app.py:85, 88
Description: Faixas/taxas de desconto, limites de nome, categorias, status, versão e porta como literais.
Impact: Intenção de negócio obscura; mudanças multi-arquivo.
Recommendation: Constantes nomeadas em `config/constants.py`.

### [LOW] Nomes pouco descritivos e shadowing de builtin
File: controllers.py:14, 24, 64, 98, 136, 160; models.py:24, 54, 65, 89, 187, 191, 193
Description: `id` sombreia o builtin; `cursor2`/`cursor3`, `prod`, `dados`; módulos genéricos.
Impact: Carga cognitiva e risco de bugs.
Recommendation: Nomes de domínio mantendo os campos externos.

### [LOW] Imports não usados e código morto
File: models.py:2; database.py:2; models.py:122; database.py:22
Description: `import sqlite3` (models) e `import os` (database) não usados; parâmetro `tipo` só com default; coluna `ativo` sem uso.
Impact: Ruído.
Recommendation: Remover imports não usados; decidir/documentar `ativo`.

```text
================================
Total: 15 findings
================================
```

**APIs depreciadas:** nenhuma ocorrência dos padrões do catálogo foi encontrada (`datetime.utcnow()`, `Model.query.get()`, `before_first_request`, `flask.Markup`, `type(x) ==`).
