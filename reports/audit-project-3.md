Li todo o código e conferi as linhas com busca textual. Segue a análise (Fase 1) e a auditoria (Fase 2), sem nenhuma alteração no projeto.

```text
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      Python
Framework:     Flask 3.0.0
Dependencies:  flask-sqlalchemy 3.1.1, flask-cors 4.0.0 (marshmallow 3.20.1,
               requests 2.31.0 e python-dotenv 1.0.0 fixados, mas não importados)
Domain:        API de gestão de tarefas (usuários, tarefas, categorias, relatórios)
Architecture:  separada só na aparência: há models/, routes/, services/ e utils/,
               mas regra de negócio e consultas estão nas rotas; services/ não é
               importado por ninguém
Source files:  15 files analyzed (1158 lines)
DB tables:     users, tasks, categories (SQLite)
================================
```

```text
================================
ARCHITECTURE AUDIT REPORT
================================
Project: task-manager-api
Stack:   Python + Flask 3.0.0
Files:   15 analyzed | ~1158 lines of code
```

## Summary
CRITICAL: 5 | HIGH: 3 | MEDIUM: 6 | LOW: 3

## Findings

### [CRITICAL] Autenticação e autorização ausentes ou falsas (AP-05)
File: routes/user_routes.py:10-211; routes/task_routes.py:11-299; routes/report_routes.py:12-223
Description: Nenhuma rota verifica identidade. O login devolve `'fake-jwt-token-' + str(user.id)` (user_routes.py:210), que ninguém confere. `role` é aceito do corpo no cadastro e na edição (user_routes.py:52,78,119-122).
Impact: Qualquer pessoa na rede cria um admin, troca a senha de qualquer usuário e apaga usuários, tarefas e categorias.
Recommendation:
  - R01.1 Emitir no login um token assinado (HMAC) com expiração, no mesmo campo `token`.
  - R01.2 Verificar assinatura (comparação em tempo constante) e expiração em toda rota não pública; responder 401 se ausente ou inválido.
  - R01.3 A cada requisição, ler o usuário no banco e recusar o inexistente ou inativo; o papel vem do banco, não do token.
  - R01.4 Cumprir a matriz de acesso abaixo nas 22 rotas, respondendo 403 quando o papel ou o dono não bater.
  - R01.5 Tratar `user_id` da tarefa como dono: quem não é admin só lê, lista, busca, conta, altera e apaga as próprias tarefas.
  - R01.6 Quem não é admin cria tarefa apenas para si (`user_id` omitido vira o próprio id; o id de outro dá 403) e não reatribui tarefa.
  - R01.7 `POST /users` anônimo cria somente `role=user`; pedir outro papel sem token de admin dá 403.
  - R01.8 Em `PUT /users/<id>`, só admin altera `role` e `active`.

### [CRITICAL] Segredos e senhas no código (AP-01)
File: app.py:11,13; services/notification_service.py:7-10; seed.py:19,26,33
Description: `SECRET_KEY = 'super-secret-key-123'`, senha de SMTP `'senha123'` e senhas de seed `'1234'`, `'abcd'`, `'pass'` (a primeira é da conta admin).
Impact: Quem lê o repositório conhece a chave da aplicação e entra como admin em qualquer instalação que rodou o seed.
Recommendation:
  - R02.1 Ler `SECRET_KEY` do ambiente, sem valor padrão; se ausente, gerar uma chave aleatória por execução e registrar aviso.
  - R02.2 Remover `services/notification_service.py`, que ninguém importa, junto com a credencial de SMTP.
  - R02.3 Ler a senha do admin do seed de `SEED_ADMIN_PASSWORD`; sem a variável, não criar conta admin.
  - R02.4 Ler as senhas das outras contas de exemplo do ambiente; sem a variável, usar senha aleatória descartada.
  - R02.5 Criar `.env.example` sem valores de segredo e documentar as variáveis no README.

### [CRITICAL] Hash de senha exposto nas respostas (AP-07)
File: models/user.py:16-25 (linha 21); routes/user_routes.py:33,85,129,209
Description: `User.to_dict()` inclui `password`, e é devolvido em consulta, cadastro, edição e login. A severidade sobe de HIGH para CRITICAL porque `GET /users/<id>` não exige autenticação.
Impact: Qualquer pessoa percorre os ids e coleta os hashes de todos os usuários.
Recommendation:
  - R03.1 Remover `password` de toda serialização de usuário; nenhuma resposta da API pode contê-lo.

### [CRITICAL] Senha com hash MD5 sem sal (AP-06)
File: models/user.py:27-32
Description: `hashlib.md5(pwd.encode()).hexdigest()` e comparação com `==`.
Impact: Os hashes obtidos são revertidos rapidamente com tabelas prontas.
Recommendation:
  - R04.1 Gravar senhas com KDF lenta e salgada (PBKDF2-SHA256, via `werkzeug.security`), inclusive no seed.
  - R04.2 Verificar a senha em tempo constante e não deixar nenhum uso de `md5` no código.

### [CRITICAL] Debug ligado e servidor exposto na rede (AP-11)
File: app.py:34
Description: `app.run(debug=True, host='0.0.0.0', port=5000)`. Classificado como CRITICAL porque o depurador do Werkzeug permite executar código (protegido só por PIN), e há entradas que provocam exceção, como `priority` em texto (task_routes.py:113).
Impact: Alguém na rede vê o código e o stack trace e pode tentar o console remoto.
Recommendation:
  - R05.1 Deixar o debug desligado por padrão, ligado somente por `FLASK_DEBUG=1`.
  - R05.2 Usar `127.0.0.1` como host padrão, configurável por `HOST`; manter a porta 5000, configurável por `PORT`.

### [HIGH] Regra de negócio e acesso a dados nas rotas (AP-08)
File: routes/task_routes.py:11-299; routes/report_routes.py:12-101,103-155,157-223; routes/user_routes.py:10-211
Description: Validação, cálculo de atraso, estatísticas e consultas ficam nos handlers. `report_routes.py` também contém o CRUD de categorias.
Impact: Nenhuma regra pode ser testada ou reutilizada sem HTTP.
Recommendation:
  - R06.1 Separar em rotas (só o mapeamento), controllers (tradução HTTP), services (regras) e models (dados).
  - R06.2 Deixar rotas e controllers sem consultas ao banco.
  - R06.3 Dar às categorias rotas, controller e service próprios, fora dos relatórios.

### [HIGH] Exclusão destrói histórico ou desfaz vínculos em silêncio (AP-16)
File: routes/user_routes.py:140-146; routes/report_routes.py:211-220; models/task.py:13-14,20-21
Description: Apagar um usuário apaga todas as suas tarefas. Apagar uma categoria zera o `category_id` das tarefas pela relação do ORM.
Impact: Uma chamada elimina o histórico de trabalho de uma pessoa, sem aviso nem como desfazer.
Recommendation:
  - R07.1 Recusar com 409 a exclusão de usuário que tenha tarefas (a desativação é feita com `active=false`).
  - R07.2 Recusar com 409 a exclusão de categoria que tenha tarefas.
  - R07.3 Ligar `PRAGMA foreign_keys=ON` em toda conexão SQLite.

### [HIGH] "Confere e grava" sem proteção contra concorrência (AP-10)
File: routes/user_routes.py:67-82,109-129,136-146
Description: A unicidade do e-mail é consultada antes de gravar. No cadastro simultâneo, a restrição `UNIQUE` falha e vira 500. Não há proteção do último admin.
Impact: Requisições paralelas geram erro 500, e o sistema pode ficar sem nenhum administrador.
Recommendation:
  - R08.1 Converter a violação de `UNIQUE` do e-mail em 409, no cadastro e na edição.
  - R08.2 Impedir com 409 a remoção, o rebaixamento e a desativação do último admin ativo, numa única instrução condicional.
  - R08.3 Fazer as exclusões de usuário e de categoria condicionais à inexistência de tarefas na mesma instrução.

### [MEDIUM] Validação ausente ou incompleta (AP-13)
File: routes/task_routes.py:87-144,162-213,242-264; routes/user_routes.py:46-78,98-125; routes/report_routes.py:169-180,196-202
Description: Tipos não são verificados: `priority` ou `title` de tipo errado, `?priority=abc` e `PUT /categories` sem corpo geram 500. `active` e `name` aceitam qualquer valor, e `user_id: 0` passa sem checagem.
Impact: Entradas simples derrubam a requisição ou gravam dados inconsistentes.
Recommendation:
  - R09.1 Exigir corpo JSON do tipo objeto em todas as escritas; responder 400 caso contrário.
  - R09.2 Validar tipo, faixa e formato de todos os campos de tarefa, usuário e categoria, na criação e na edição.
  - R09.3 Validar os parâmetros numéricos da busca, respondendo 400.
  - R09.4 Responder 404 para `user_id` ou `category_id` inexistente, inclusive `0`.

### [MEDIUM] Tratamento de erros disperso e exceções engolidas (AP-15)
File: routes/task_routes.py:62,137,204,221,236; routes/report_routes.py:186,207,221; routes/user_routes.py:87,130,149; utils/helpers.py:46,49,88
Description: Vários `except:` genéricos devolvem 500 sem registrar a causa.
Impact: Falhas ficam sem diagnóstico, e erros do framework saem em HTML.
Recommendation:
  - R10.1 Criar um tratamento central que responda `{"error": ...}` em JSON para 4xx e 500, com o detalhe só no log.
  - R10.2 Remover todos os `except:` sem tipo.

### [MEDIUM] Consultas N+1 (AP-12)
File: routes/task_routes.py:41-57; routes/user_routes.py:14-22; routes/report_routes.py:53-68,161-164
Description: Há consulta por item dentro de laço para usuário, categoria e contagens.
Impact: O número de consultas cresce com o volume de dados.
Recommendation:
  - R11.1 Usar carregamento antecipado ou agregação nas quatro listagens, mantendo os campos da resposta.

### [MEDIUM] Código duplicado (AP-14)
File: routes/task_routes.py:17-39,71-80,96-113,167-183,283-287; routes/user_routes.py:61,106,162-180; routes/report_routes.py:33-43,132-135; models/task.py:38-60
Description: A regra de atraso, a serialização e a validação são repetidas, apesar de existirem `Task.is_overdue()` e `process_task_data()`.
Impact: Uma correção precisa ser feita em vários lugares e as cópias divergem.
Recommendation:
  - R12.1 Manter uma única implementação da regra de atraso, usada por todos.
  - R12.2 Manter uma única serialização de tarefa e uma única validação por entidade.

### [MEDIUM] Aplicação montada no import (AP-09)
File: app.py:9-31; seed.py:2
Description: A app é global, e importar o módulo já cria as tabelas. Severidade reduzida de HIGH porque não há estado mutável por requisição.
Impact: Não é possível criar a app com outra configuração ou banco para testes.
Recommendation:
  - R13.1 Criar `create_app()` com a configuração num módulo próprio, mantendo `python app.py` e `python seed.py`.

### [MEDIUM] APIs deprecated ou legadas (AP-17)
File: models/category.py:11; models/task.py:15,16,52; models/user.py:14; routes/task_routes.py:31,42,51,67,72,117,122,158,188,195,215,227,285; routes/user_routes.py:29,94,136,155,172; routes/report_routes.py:35,42,45,71,105,133,192,213; seed.py:6
Description: Uso de `datetime.utcnow()`, `Model.query.get()` e `Model.query`.
Impact: Avisos no Python 3.12+ e remoção futura.
Recommendation:
  - R14.1 Substituir `datetime.utcnow` por um utilitário baseado em `datetime.now(timezone.utc)`, mantendo o formato das datas.
  - R14.2 Substituir `Model.query.get()` por `db.session.get()`.
  - R14.3 Substituir `Model.query` por `db.session.execute(select(...))` ou equivalente 2.0.

### [LOW] Números e strings mágicos (AP-19)
File: routes/task_routes.py:96-113,167-182; routes/user_routes.py:64,71,115,120; models/task.py:11-12; utils/helpers.py:110-116
Description: Status, papéis e limites são repetidos como literais, e as constantes existentes não são usadas.
Impact: Mudar uma regra exige caçar literais.
Recommendation:
  - R15.1 Definir status, papéis e limites num único módulo de constantes e usá-los em todo o código.

### [LOW] Código morto, dependências sem uso e `print` como log (AP-20)
File: app.py:7; utils/helpers.py:1-116; models/task.py:38-48; models/user.py:34-38; requirements.txt:4-6; routes/task_routes.py:7,149,153,219,234; routes/user_routes.py:6,83,89,147
Description: Há imports, funções e três dependências sem uso, e o log é feito com `print`.
Impact: Ruído na leitura e superfície de dependências desnecessária.
Recommendation:
  - R16.1 Remover imports, funções e módulos sem uso.
  - R16.2 Remover `marshmallow`, `requests` e `python-dotenv` do `requirements.txt`.
  - R16.3 Usar `logging` na aplicação no lugar de `print` (o resumo do seed no terminal pode continuar).

### [LOW] Nomes pouco claros (AP-18)
File: routes/report_routes.py:24-28,33,55,161; routes/task_routes.py:16; seed.py:16-59
Description: Nomes como `p1` a `p5`, `t`, `u`, `c`, `u1` e `c1`.
Impact: Leitura mais lenta.
Recommendation:
  - R17.1 Renomear essas variáveis para nomes descritivos, sem mudar os campos da API.

## Matriz de acesso
| Método | Rota | Hoje | Deve exigir | Motivo |
|---|---|---|---|---|
| GET | `/` | público | público | identificação da API |
| GET | `/health` | público | público | health check |
| POST | `/login` | público | público | obtém o token |
| POST | `/users` | público, aceita qualquer papel | público (só `user`); outro papel: admin | cadastro próprio |
| GET | `/users` | público | admin | lista de dados pessoais |
| GET | `/users/<id>` | público | dono ou admin | dados pessoais |
| PUT | `/users/<id>` | público | dono ou admin; `role`/`active`: admin | evita tomada de conta |
| DELETE | `/users/<id>` | público | admin | destrutivo |
| GET | `/users/<id>/tasks` | público | dono ou admin | dados da pessoa |
| GET | `/tasks` | público | autenticado (só as próprias; admin vê todas) | dados de trabalho |
| GET | `/tasks/<id>` | público | dono ou admin | idem |
| POST | `/tasks` | público | autenticado (para si; admin para qualquer um) | escrita |
| PUT | `/tasks/<id>` | público | dono ou admin | escrita |
| DELETE | `/tasks/<id>` | público | dono ou admin | destrutivo |
| GET | `/tasks/search` | público | autenticado (escopo próprio) | evita contornar o dono |
| GET | `/tasks/stats` | público | autenticado (escopo próprio) | idem |
| GET | `/categories` | público | público | catálogo sem dado pessoal |
| POST | `/categories` | público | admin | catálogo compartilhado, sem dono |
| PUT | `/categories/<id>` | público | admin | idem |
| DELETE | `/categories/<id>` | público | admin | destrutivo |
| GET | `/reports/summary` | público | admin | relatório gerencial com nomes |
| GET | `/reports/user/<id>` | público | dono ou admin | dados pessoais |

## APIs deprecated
- **`datetime.utcnow`** (deprecated desde o Python 3.12; a máquina tem 3.9.6): models/category.py:11; models/task.py:15,16,52; models/user.py:14; routes/task_routes.py:31,72,215,285; routes/user_routes.py:172; routes/report_routes.py:35,42,45,71,133; seed.py:66,67,69,70,74; utils/helpers.py:38; services/notification_service.py:35. Equivalente: `datetime.now(timezone.utc)`.
- **`Model.query.get()`** (legado no SQLAlchemy 2.0): routes/task_routes.py:42,51,67,117,122,158,188,195,227; routes/user_routes.py:29,94,136,155; routes/report_routes.py:105,192,213. Equivalente: `db.session.get()`.
- **`Model.query`** (legado): routes/task_routes.py, routes/user_routes.py, routes/report_routes.py e seed.py. Equivalente: `select()` com `db.session.execute()`.

## Observações
- **Senhas já gravadas:** hashes MD5 de um `tasks.db` existente deixarão de funcionar. O caminho previsto é rodar `python seed.py`, que **apaga todos os dados**. Se houver dados reais nesse banco, avise antes de confirmar.
- **Clientes da API:** passarão a precisar enviar `Authorization: Bearer <token>`.
- **Sem admin por padrão:** o seed só cria o admin se `SEED_ADMIN_PASSWORD` estiver definida.
- **Fora do escopo:** não há limite de tentativas de login, o CORS é aberto para qualquer origem, o cadastro revela se um e-mail já existe, a senha mínima é de 4 caracteres e não há paginação.
- **Papel `manager`:** não tem privilégio definido no código, então será tratado como `user`.
- **Injeção (AP-02) e god file (AP-03):** não encontrei injeção, pois as consultas passam pelo ORM com parâmetros. Também não há um arquivo único que concentre tudo.

================================
Total: 17 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
