```text
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      Python
Framework:     Flask 3.1.1
Dependencies:  flask==3.1.1, flask-cors==5.0.1; sqlite3 (biblioteca padrão)
Domain:        API de e-commerce (produtos, usuários, pedidos e itens, relatório de vendas)
Architecture:  Separada só na aparência: app.py registra rotas e tem SQL em rotas admin;
               controllers.py mistura HTTP, validação, regra e SQL (health); models.py
               concentra quatro domínios, SQL e regra de negócio; conexão global em database.py
Source files:  4 files analyzed (780 lines)
DB tables:     produtos, usuarios, pedidos, itens_pedido
================================
```

Como inicia: `python app.py`, em `0.0.0.0:5000`. Não lê nenhuma variável de ambiente. O schema e o seed rodam na primeira conexão, no arquivo `loja.db`. São 19 rotas.

```text
================================
ARCHITECTURE AUDIT REPORT
================================
Project: code-smells-project
Stack:   Python + Flask 3.1.1
Files:   4 analyzed | ~780 lines of code
```

## Summary
CRITICAL: 7 | HIGH: 5 | MEDIUM: 4 | LOW: 3

## Findings

### [CRITICAL] Injeção de SQL (AP-02)
File: models.py:28; models.py:47-50; models.py:57-61; models.py:68; models.py:92; models.py:109-111; models.py:126-129; models.py:140; models.py:148-151; models.py:155; models.py:157-166; models.py:174; models.py:188; models.py:192; models.py:220; models.py:224; models.py:279-281; models.py:289-299
Description: As consultas são montadas por concatenação, por exemplo `"... WHERE email = '" + email + "' AND senha = '" + senha + "'"`.
Impact: Qualquer anônimo entra como administrador com `' OR '1'='1' --` no login, ou extrai a tabela de usuários pela busca de produtos. Um nome com apóstrofo também quebra o cadastro.
Recommendation:
  - R01.1 Passar todos os valores por parâmetros `?` em todas as consultas, sem concatenar nem interpolar dado em SQL.
  - R01.2 Montar os filtros dinâmicos da busca com cláusulas fixas e parâmetros, incluindo os padrões de `LIKE`.

### [CRITICAL] Autenticação e autorização ausentes (AP-05)
File: app.py:11-30; app.py:47-78; controllers.py:167-186; controllers.py:195
Description: Nenhuma rota verifica identidade. O login não devolve credencial, e `POST /pedidos` aceita o `usuario_id` do corpo.
Impact: Um anônimo altera o catálogo, lê os dados de todos os usuários, cria pedidos em nome de terceiros e apaga o banco.
Recommendation:
  - R02.1 Fazer `POST /login` devolver um token assinado e com expiração, no campo `token`.
  - R02.2 Verificar em cada requisição protegida a assinatura e a expiração, respondendo 401 se o token faltar ou for inválido.
  - R02.3 Carregar do banco, a cada requisição, o usuário e o papel do token, respondendo 401 se ele não existir.
  - R02.4 Ler a chave de assinatura de `SECRET_KEY`; sem a variável, gerar uma chave aleatória por execução e registrar um aviso.
  - R02.5 Aplicar a matriz de acesso abaixo em todas as rotas, respondendo 403 quando o papel ou o dono não conferir.
  - R02.6 Em `POST /pedidos`, recusar com 403 um `usuario_id` diferente do usuário do token, salvo para admin.
  - R02.7 Criar usuários pela rota pública sempre com o papel `cliente`, ignorando `tipo` no corpo.
  - R02.8 Preservar as contas de administrador em `POST /admin/reset-db`.

### [CRITICAL] Endpoints perigosos (AP-04)
File: app.py:47-57; app.py:59-78
Description: `/admin/query` executa o SQL recebido no corpo, e `/admin/reset-db` apaga as quatro tabelas. Ambas são públicas.
Impact: Controle total do banco por qualquer pessoa na rede.
Recommendation:
  - R03.1 Remover a execução de SQL arbitrário, deixando `POST /admin/query` responder 410.
  - R03.2 Exigir papel de admin em `POST /admin/reset-db`.

### [CRITICAL] Segredos e senhas no código (AP-01)
File: app.py:7; controllers.py:289; database.py:75-79
Description: `SECRET_KEY = "minha-chave-super-secreta-123"`, repetida na resposta do health check. O seed cria o admin com `admin123` e clientes com `123456` e `senha123`.
Impact: Quem lê o repositório conhece a senha do administrador de qualquer instalação.
Recommendation:
  - R04.1 Remover do código, do README e dos exemplos o literal da chave e as três senhas, sem valor padrão de reserva.
  - R04.2 Criar o admin do seed somente quando `ADMIN_PASSWORD` estiver definida.
  - R04.3 Dar às contas de exemplo a senha de `SEED_USER_PASSWORD` ou, sem a variável, uma senha aleatória descartada.
  - R04.4 Documentar no README e num `.env.example` as variáveis de ambiente, sem valores de segredo.

### [CRITICAL] Senhas em texto puro (AP-06)
File: database.py:75-83; models.py:105-120; models.py:122-131
Description: A senha é gravada como recebida e comparada dentro do `SELECT`.
Impact: Um vazamento do banco expõe as senhas de todos os usuários.
Recommendation:
  - R05.1 Gravar as senhas do cadastro e do seed com KDF lenta e sal (`werkzeug.security`).
  - R05.2 Verificar a senha no login com a função de verificação do hash, fora do SQL.
  - R05.3 Converter para hash, no boot, as senhas em texto puro de um `loja.db` já existente.

### [CRITICAL] Exposição de dados sensíveis (AP-07)
File: models.py:83; models.py:99; controllers.py:128-144; controllers.py:161; controllers.py:179-182; controllers.py:276-290
Description: `GET /usuarios` e `GET /usuarios/<id>` devolvem o campo `senha`. O health check devolve `secret_key`, `db_path`, `debug` e contagens do negócio, e os logs gravam e-mails. Subi de HIGH para CRITICAL porque as senhas saem em texto puro para anônimos.
Impact: Uma única requisição entrega todas as credenciais.
Recommendation:
  - R06.1 Serializar usuários apenas com `id`, `nome`, `email`, `tipo` e `criado_em`.
  - R06.2 Reduzir a resposta de `/health` a `status`, `database` e `versao`.
  - R06.3 Registrar nos logs somente ids, sem e-mail nem senha.

### [CRITICAL] God file (AP-03)
File: models.py:1-314; controllers.py:1-292; app.py:47-78
Description: `models.py` reúne produtos, usuários, pedidos e relatório. `controllers.py` atende todos os domínios e consulta o banco direto, e `app.py` tem SQL em rotas.
Impact: Qualquer mudança afeta domínios sem relação, e nada pode ser testado isoladamente.
Recommendation:
  - R07.1 Separar models, controllers e rotas por domínio, em camadas.
  - R07.2 Deixar o `app.py` apenas com a composição e a inicialização.
  - R07.3 Restringir o SQL à camada de dados (models e banco).
  - R07.4 Remover `models.py` e `controllers.py` monolíticos.

### [HIGH] Regra de negócio misturada a HTTP e dados (AP-08)
File: controllers.py:43-54; controllers.py:208-210; controllers.py:247-250; models.py:133-169; models.py:256-262
Description: Validação de produto e notificações simuladas ficam nos handlers. Cálculo de total, baixa de estoque e faixas de desconto ficam misturados ao SQL.
Impact: As regras não são testáveis sem HTTP e banco.
Recommendation:
  - R08.1 Mover para services as regras de pedido (total, estoque) e de desconto.
  - R08.2 Mover as notificações simuladas para um service de notificação.
  - R08.3 Deixar nos controllers somente a leitura da requisição, a chamada às camadas e a resposta.

### [HIGH] Estado global mutável (AP-09)
File: database.py:4-11
Description: Uma única conexão global, com `check_same_thread=False`, serve todas as requisições.
Impact: O `commit` de uma requisição grava escritas pela metade de outra.
Recommendation:
  - R09.1 Abrir uma conexão por requisição e fechá-la ao final.
  - R09.2 Montar as dependências (configuração e banco) numa factory da aplicação, sem variável global mutável.
  - R09.3 Criar o schema e o seed na inicialização, de forma que um segundo boot não duplique registros.

### [HIGH] Escritas em várias etapas sem proteção (AP-10)
File: models.py:122-131; models.py:133-169
Description: O estoque é conferido e só depois baixado, sem transação nem rollback. O mesmo produto repetido em `itens` passa na conferência. O e-mail não tem unicidade.
Impact: Estoque negativo, pedidos pela metade e várias contas com o mesmo e-mail.
Recommendation:
  - R10.1 Criar o pedido numa transação única, iniciada com `BEGIN IMMEDIATE`, com rollback em qualquer falha.
  - R10.2 Baixar o estoque com `UPDATE` condicional (`estoque >= ?`), recusando o pedido com 400 se nenhuma linha mudar.
  - R10.3 Criar índice único para o e-mail dos usuários, interrompendo o boot com mensagem clara se um banco antigo já tiver duplicados.
  - R10.4 Responder 409 ao cadastro de e-mail repetido, inclusive sob requisições paralelas.

### [HIGH] Debug ligado e erros internos expostos (AP-11)
File: app.py:8; app.py:77-78; app.py:88; controllers.py:12, 22, 62, 96, 109, 126, 134, 144, 165, 186, 220, 227, 235, 255, 262, 292
Description: `debug=True` em `0.0.0.0`, e `str(e)` é devolvido ao cliente.
Impact: O debugger do Werkzeug fica exposto na rede, e as mensagens revelam schema e SQL.
Recommendation:
  - R11.1 Desligar o debug por padrão, ligando-o somente por `DEBUG`.
  - R11.2 Responder a erros inesperados com mensagem genérica e gravar o detalhe no log.
  - R11.3 Ler `HOST` e `PORT` do ambiente, mantendo os padrões `0.0.0.0` e `5000`.

### [HIGH] Validação ausente ou incompleta (AP-13)
File: controllers.py:28-54; controllers.py:72-90; controllers.py:118-121; controllers.py:153-160; controllers.py:169-174; controllers.py:195-203; controllers.py:238-245; app.py:61-62
Description: Tipos não são conferidos, e a atualização de produto não valida nome nem categoria. Quantidade negativa é aceita, e atualizar um pedido inexistente retorna sucesso. Subi de MEDIUM para HIGH pelo efeito sobre estoque e faturamento.
Impact: Um cliente cria um pedido com total negativo e aumenta o estoque. Entradas malformadas geram 500.
Recommendation:
  - R12.1 Responder 400 a corpo ausente, JSON inválido ou corpo que não seja objeto, em todas as rotas de escrita.
  - R12.2 Validar tipos e faixas do produto na criação e na atualização (`nome` de 2 a 200 caracteres, `preco` numérico ≥ 0, `estoque` inteiro ≥ 0, `categoria` permitida).
  - R12.3 Exigir em cada item do pedido `produto_id` inteiro e `quantidade` inteira ≥ 1.
  - R12.4 Validar o cadastro e o login: campos do tipo texto e e-mail em formato válido no cadastro.
  - R12.5 Responder 400 a `preco_min` ou `preco_max` não numérico.
  - R12.6 Responder 404 a status de pedido inexistente e a pedido para usuário inexistente.

### [MEDIUM] Consultas N+1 (AP-12)
File: models.py:171-201; models.py:203-233
Description: Há uma consulta de itens por pedido e uma de nome por item.
Impact: O número de consultas cresce com o volume de pedidos.
Recommendation:
  - R13.1 Carregar pedidos, itens e nomes com JOIN ou `IN`, em número fixo de consultas e com o mesmo formato de resposta.

### [MEDIUM] Duplicação (AP-14)
File: models.py:12-21, 31-40, 304-313; models.py:79-86, 95-102; models.py:171-233; controllers.py:28-46, 72-90
Description: Serialização, montagem de pedidos e validação de produto aparecem repetidas.
Impact: As cópias já divergem, como na validação da atualização.
Recommendation:
  - R14.1 Manter uma única serialização de produto e uma de usuário.
  - R14.2 Manter uma única montagem de pedidos, usada pelas duas listagens.
  - R14.3 Manter uma única validação de produto, usada na criação e na atualização.

### [MEDIUM] Tratamento de erros disperso (AP-15)
File: controllers.py:5-292; app.py:68-78
Description: Cada handler repete `try/except Exception`, com formatos de erro diferentes.
Impact: Comportamento inconsistente, com erros do cliente virando 500.
Recommendation:
  - R15.1 Tratar os erros num handler central, removendo os `try/except` genéricos dos controllers.
  - R15.2 Responder a todos os erros, incluindo 404 e 405 de rota, em JSON com `erro` e `sucesso: false`.

### [MEDIUM] Integridade referencial (AP-16)
File: models.py:65-70; database.py:36-53
Description: Apagar um produto deixa itens de pedido órfãos, e não há chaves estrangeiras.
Impact: O histórico de vendas passa a mostrar "Desconhecido".
Recommendation:
  - R16.1 Recusar com 409 a exclusão de produto que tenha itens de pedido.
  - R16.2 Declarar chaves estrangeiras em `pedidos` e `itens_pedido` nos bancos novos e ativar `PRAGMA foreign_keys`.

### [LOW] Nomes opacos (AP-18)
File: controllers.py:14, 56, 64, 98, 160; models.py:24, 54, 65, 89, 187, 191, 219, 223
Description: `id` encobre a função nativa, e há `cursor2` e `cursor3`.
Impact: Leitura mais difícil e risco de erro.
Recommendation:
  - R17.1 Usar nomes descritivos (`produto_id`, `usuario_id`), sem mudar URLs nem campos da API.

### [LOW] Números e strings mágicos (AP-19)
File: controllers.py:47-52; controllers.py:242; models.py:149; models.py:247-262
Description: Categorias, status, limites e faixas de desconto aparecem como literais.
Impact: Mudar uma regra exige caçar as ocorrências.
Recommendation:
  - R18.1 Extrair categorias, status, papéis, limites de nome e faixas de desconto para constantes nomeadas.

### [LOW] Código morto e `print` como log (AP-20)
File: database.py:2; models.py:2; app.py:56, 83-86; controllers.py:8, 11, 57, 61, 106, 161, 179, 182, 208-210, 219, 248, 250
Description: Há imports sem uso e `print` no lugar de log.
Impact: Logs sem nível nem controle.
Recommendation:
  - R19.1 Remover os imports sem uso.
  - R19.2 Substituir todos os `print` por `logging`.

## Matriz de acesso
| Método | Rota | Hoje | Deve exigir | Motivo |
|---|---|---|---|---|
| GET | `/` | público | público | índice da API |
| GET | `/health` | público | público | monitoramento |
| GET | `/produtos` | público | público | catálogo |
| GET | `/produtos/busca` | público | público | catálogo |
| GET | `/produtos/<id>` | público | público | catálogo |
| POST | `/produtos` | público | admin | produto não tem dono |
| PUT | `/produtos/<id>` | público | admin | produto não tem dono |
| DELETE | `/produtos/<id>` | público | admin | operação destrutiva |
| GET | `/usuarios` | público | admin | dados pessoais de todos |
| GET | `/usuarios/<id>` | público | dono ou admin | dados pessoais |
| POST | `/usuarios` | público | público | cadastro próprio, sempre `cliente` |
| POST | `/login` | público | público | obtenção do token |
| POST | `/pedidos` | público | autenticado (dono ou admin) | pedido em nome de um usuário |
| GET | `/pedidos` | público | admin | pedidos de todos |
| GET | `/pedidos/usuario/<usuario_id>` | público | dono ou admin | dados pessoais |
| PUT | `/pedidos/<pedido_id>/status` | público | admin | gestão do pedido |
| GET | `/relatorios/vendas` | público | admin | relatório gerencial |
| POST | `/admin/reset-db` | público | admin | operação destrutiva |
| POST | `/admin/query` | público | removida (410) | execução arbitrária de SQL |

## APIs deprecated
Nenhuma encontrada. Procurei por `utcnow`, `utcfromtimestamp`, `imp`, `distutils`, `before_first_request`, `FLASK_ENV`, `JSONEncoder` e `query.get`. A linha de base da Fase 3 confirmará em execução, com os avisos ligados.

## Observações
- Cancelar um pedido não devolve o estoque, embora o log diga "Devolver estoque" (controllers.py:250). Também não há regra de transição entre status. Implementar isso é funcionalidade nova.
- As senhas do seed continuam no histórico do git. Um `loja.db` antigo mantém essas senhas mesmo depois de convertidas em hash, então troque-as ou apague o arquivo.
- O CORS aceita qualquer origem (app.py:9). Com token em cabeçalho o risco é menor, mas convém restringir em produção.
- `flask-cors==5.0.1` tem vulnerabilidades publicadas, corrigidas na linha 6.x. A atualização de dependências ficou fora do escopo.
- Não há rate limit no login nem paginação nas listagens.
- O servidor continuará sendo o de desenvolvimento do Flask. Em produção, use um servidor WSGI.

**Mudanças de contrato se a Fase 3 for aprovada:** as rotas protegidas passam a exigir `Authorization: Bearer <token>`, `/admin/query` responde 410, `senha` sai das respostas e `/health` fica reduzido. Para ter um admin num banco novo, será preciso definir `ADMIN_PASSWORD`.

================================
Total: 19 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
