```text
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      JavaScript (Node.js, CommonJS)
Framework:     Express 4.22.1 (manifesto: ^4.18.2)
Dependencies:  express 4.22.1, sqlite3 5.1.7
Domain:        API de LMS com checkout de cursos (usuários, cursos, matrículas, pagamentos, auditoria)
Architecture:  Monolítica: AppManager concentra conexão, esquema, seed, rotas, regra de negócio e SQL
Source files:  3 files analyzed (180 lines)
DB tables:     users, courses, enrollments, payments, audit_logs (SQLite em memória)
================================
```

```text
================================
ARCHITECTURE AUDIT REPORT
================================
Project: ecommerce-api-legacy
Stack:   JavaScript (Node.js) + Express 4.22.1
Files:   3 analyzed | ~180 lines of code
```

## Summary
CRITICAL: 6 | HIGH: 5 | MEDIUM: 2 | LOW: 4

## Findings

### [CRITICAL] Segredos e senhas no código (AP-01)
File: `src/utils.js:1-7`; `src/AppManager.js:18`; `src/AppManager.js:68`; `api.http:10`; `api.http:22`
Description: há senha de banco, chave de gateway `pk_live_…` e usuário SMTP no fonte. O seed grava a senha `'123'`, uma conta sem senha informada recebe `"123456"`, e `api.http` traz senhas literais.
Impact: quem lê o repositório obtém credenciais com aparência de produção. Contas criadas sem senha ficam todas com uma senha conhecida.
Recommendation:
  - R01.1 Remover `dbUser`, `dbPass`, `smtpUser` e `paymentGatewayKey`, que nenhuma funcionalidade usa (a chave só aparece num log).
  - R01.2 Ler todo segredo e senha restante (`TOKEN_SECRET`, `ADMIN_EMAIL`, `ADMIN_PASSWORD`, `SEED_USER_PASSWORD`) do ambiente, sem valor padrão.
  - R01.3 Dar ao usuário do seed a senha de `SEED_USER_PASSWORD` ou, sem ela, uma senha aleatória descartada.
  - R01.4 Remover a senha padrão `"123456"` e exigir `pwd` no checkout.
  - R01.5 Substituir as senhas literais de `api.http` por variáveis lidas do ambiente.
  - R01.6 Documentar as variáveis no README sem nenhum valor de senha ou chave.

### [CRITICAL] Autenticação e autorização ausentes (AP-05)
File: `src/AppManager.js:28`; `src/AppManager.js:40-75`; `src/AppManager.js:80`; `src/AppManager.js:131`
Description: nenhuma rota verifica identidade. O checkout com um e-mail já cadastrado ignora `pwd` e matricula na conta existente.
Impact: qualquer pessoa lê o relatório financeiro com nomes de alunos, apaga qualquer usuário por id e age em nome de quem tiver o e-mail conhecido.
Recommendation:
  - R02.1 Cumprir a matriz de acesso abaixo em todas as rotas.
  - R02.2 Criar `POST /api/login`, que recebe `eml` e `pwd` e devolve um token assinado (HMAC) com expiração.
  - R02.3 Verificar o token a cada requisição protegida: assinatura em tempo constante, expiração, usuário existente e papel lido do banco.
  - R02.4 Assinar com `TOKEN_SECRET` ou, sem ela, com chave aleatória por execução, emitindo um aviso.
  - R02.5 Criar a conta admin somente quando `ADMIN_EMAIL` e `ADMIN_PASSWORD` estiverem definidas.
  - R02.6 Nunca aceitar o papel vindo do corpo da requisição.
  - R02.7 No checkout com e-mail existente, exigir a senha correta da conta e responder 401 se estiver errada.
  - R02.8 Recusar com 409 a remoção do último administrador.

### [CRITICAL] Hash de senha caseiro e senha em claro (AP-06)
File: `src/utils.js:17-23`; `src/AppManager.js:18`; `src/AppManager.js:68`
Description: `badCrypto` repete os 2 primeiros caracteres do base64 e corta em 10, sem sal. O seed grava a senha em texto puro.
Impact: o resultado depende só do começo da senha, então senhas diferentes colidem e o conteúdo é parcialmente reversível.
Recommendation:
  - R03.1 Gravar senhas com `crypto.scrypt` e sal aleatório por usuário, inclusive no seed e na conta admin.
  - R03.2 Verificar senhas com `crypto.timingSafeEqual`.
  - R03.3 Remover `badCrypto`.

### [CRITICAL] Entrada não validada derruba o processo (AP-13)
File: `src/AppManager.js:29-35`; `src/AppManager.js:46`; `src/AppManager.js:68`; `src/AppManager.js:132`
Description: o checkout só testa presença. Com `card` numérico, `cc.startsWith` lança `TypeError` dentro de um callback do SQLite. Um `pwd` numérico faz o mesmo em `Buffer.from`, quando o usuário é novo. `c_id`, o e-mail e o `id` da remoção não têm formato verificado. A severidade subiu de MEDIUM para CRITICAL pelo impacto.
Impact: uma única requisição anônima encerra o servidor e apaga o banco em memória.
Recommendation:
  - R04.1 Validar no checkout que `usr`, `eml`, `pwd` e `card` são strings não vazias, `eml` com formato de e-mail e `card` só com 13 a 19 dígitos, respondendo 400 caso contrário.
  - R04.2 Validar `c_id` e o `:id` da remoção como inteiros positivos, respondendo 400 caso contrário.
  - R04.3 Normalizar o e-mail (sem espaços nas pontas, em minúsculas) no checkout e no login.
  - R04.4 Validar `eml` e `pwd` no login como strings não vazias, respondendo 400 caso contrário.

### [CRITICAL] Cartão e chave do gateway no log (AP-07)
File: `src/AppManager.js:45`
Description: `console.log(\`Processando cartão ${cc} na chave ${config.paymentGatewayKey}\`)`. A severidade subiu de HIGH para CRITICAL porque é o número completo do cartão.
Impact: quem acessa os logs obtém cartões e a chave de pagamento.
Recommendation:
  - R05.1 Não registrar em log o número completo do cartão; se registrar, só os 4 últimos dígitos.
  - R05.2 Não registrar em log nenhuma chave, senha ou token.

### [CRITICAL] God class (AP-03)
File: `src/AppManager.js:1-141`; `src/app.js:8-10`
Description: uma classe contém conexão, esquema, seed, três rotas, regra de pagamento, relatório e SQL de cinco tabelas.
Impact: nenhuma parte é testável isoladamente, e qualquer mudança afeta todas.
Recommendation:
  - R06.1 Separar em config, database, models, services, controllers, routes e middlewares, por domínio.
  - R06.2 Apagar `AppManager.js` e deixar `app.js` apenas como composição.

### [HIGH] Escritas sem transação nem restrições (AP-10)
File: `src/AppManager.js:12-16`; `src/AppManager.js:40-75`; `src/AppManager.js:50-61`
Description: o código consulta o e-mail e depois insere, sem `UNIQUE`. O usuário é criado antes da decisão do pagamento. Matrícula, pagamento e auditoria são gravados separadamente.
Impact: requisições paralelas criam usuários duplicados, um cartão recusado deixa a conta criada e uma falha deixa matrícula sem pagamento.
Recommendation:
  - R07.1 Gravar usuário, matrícula, pagamento e auditoria numa única transação com rollback.
  - R07.2 Serializar as transações sobre a conexão compartilhada.
  - R07.3 Declarar `UNIQUE` em `users.email`.
  - R07.4 Declarar `UNIQUE(user_id, course_id)` em `enrollments` e responder 409 à matrícula repetida.
  - R07.5 Não persistir nada quando o pagamento for recusado.

### [HIGH] Regra de negócio nos handlers (AP-08)
File: `src/AppManager.js:28-78`; `src/AppManager.js:80-129`
Description: a decisão de pagamento, a criação de conta, a matrícula, o cálculo de receita e o SQL estão dentro das rotas.
Impact: a regra não pode ser testada nem reutilizada sem subir o HTTP.
Recommendation:
  - R08.1 Mover a decisão de pagamento, a matrícula e o cálculo de receita para services.
  - R08.2 Deixar todo o SQL em models ou na camada de database, e os controllers só traduzindo HTTP.

### [HIGH] Estado global mutável e acoplamento rígido (AP-09)
File: `src/utils.js:9-15`; `src/AppManager.js:5-8`; `src/app.js:8`
Description: `globalCache` é escrito a cada checkout e nunca lido. A classe cria a própria conexão.
Impact: a memória cresce sem uso, e não há como injetar um banco de teste.
Recommendation:
  - R09.1 Remover `globalCache` e `logAndCache`.
  - R09.2 Passar a conexão e a configuração por parâmetro, montadas no ponto de composição.
  - R09.3 Iniciar o `listen` somente depois de esquema e seed concluídos.

### [HIGH] Erros de banco ignorados (AP-15)
File: `src/AppManager.js:38`; `src/AppManager.js:57`; `src/AppManager.js:92-93`; `src/AppManager.js:104-106`; `src/AppManager.js:133-135`
Description: os erros de auditoria, usuário, pagamento e remoção são ignorados. Em `:93`, `enrollments.length` é lido sem testar `err`. Em `:38`, falha de banco vira 404.
Impact: o sistema responde sucesso para operações que falharam, e uma falha no relatório derruba o processo.
Recommendation:
  - R10.1 Propagar todo erro de banco até um middleware central de erro.
  - R10.2 Responder os erros num formato único (texto puro, como hoje), com 500 genérico e detalhe só no log.

### [HIGH] Stack trace na resposta de erro (AP-11)
File: `src/app.js:6`
Description: não há middleware de erro. Com JSON malformado e sem `NODE_ENV=production`, o handler padrão do Express devolve a pilha de chamadas.
Impact: qualquer cliente vê caminhos internos e a estrutura da aplicação.
Recommendation:
  - R11.1 Responder JSON malformado com 400 e mensagem genérica, sem stack trace, qualquer que seja o `NODE_ENV`.

### [MEDIUM] Integridade referencial (AP-16)
File: `src/AppManager.js:14-15`; `src/AppManager.js:131-137`
Description: não há chaves estrangeiras. A remoção deixa matrículas e pagamentos órfãos, como a própria resposta admite, e responde 200 para id inexistente.
Impact: o relatório passa a mostrar alunos `Unknown`.
Recommendation:
  - R12.1 Declarar as chaves estrangeiras e ativar `PRAGMA foreign_keys = ON`.
  - R12.2 Recusar com 409 a remoção de usuário com matrículas.
  - R12.3 Responder 404 à remoção de usuário inexistente.

### [MEDIUM] Consultas N+1 (AP-12)
File: `src/AppManager.js:83-128`
Description: há uma consulta por curso e duas por matrícula. A ordem do resultado depende da ordem em que os callbacks terminam.
Impact: o custo cresce com o número de matrículas, e a ordem da resposta pode variar.
Recommendation:
  - R13.1 Montar o relatório com uma única consulta com JOIN, mantendo o formato `{course, revenue, students}` e incluindo cursos sem alunos.
  - R13.2 Ordenar por id de curso e de matrícula.

### [LOW] Callbacks aninhados, API legada (AP-17)
File: `src/AppManager.js:37-77`; `src/AppManager.js:83-128`
Description: há até cinco níveis de callbacks do `sqlite3`, com `self = this` e contadores manuais.
Impact: o fluxo de erro é difícil de acompanhar.
Recommendation:
  - R14.1 Envolver o `sqlite3` em Promises e usar `async`/`await` em todo o fluxo.

### [LOW] Nomes opacos (AP-18)
File: `src/AppManager.js:29-33`; `src/AppManager.js:52`; `src/utils.js:17`
Description: os nomes são `u`, `e`, `p`, `cid`, `cc` e `enrId`.
Impact: a leitura fica mais lenta e sujeita a engano.
Recommendation:
  - R15.1 Usar nomes descritivos internamente, mantendo os campos da API (`usr`, `eml`, `pwd`, `c_id`, `card`).

### [LOW] Números e strings mágicos (AP-19)
File: `src/AppManager.js:46-48`; `src/AppManager.js:108`; `src/utils.js:6`; `src/utils.js:19-22`
Description: `"PAID"`, `"DENIED"`, o prefixo `"4"` e a porta aparecem como literais soltos.
Impact: mudar uma regra exige caçar as ocorrências.
Recommendation:
  - R16.1 Extrair status de pagamento, prefixo aprovado e papéis para constantes.
  - R16.2 Ler a porta de `PORT`, com padrão 3000.

### [LOW] Código morto e logs soltos (AP-20)
File: `src/AppManager.js:2`; `src/utils.js:10`; `src/utils.js:25`; `src/app.js:13`
Description: `totalRevenue` é importado e não usado, e o log é feito com `console.log` direto.
Impact: há ruído e falsa impressão de funcionalidade.
Recommendation:
  - R17.1 Remover `utils.js` e todo import ou variável sem uso.
  - R17.2 Centralizar o log num módulo logger.

## Matriz de acesso
| Método | Rota | Hoje | Deve exigir | Motivo |
|---|---|---|---|---|
| POST | `/api/checkout` | público | público; se o e-mail já existe, senha correta | é a compra com cadastro próprio |
| POST | `/api/login` (nova) | não existe | público, com credenciais válidas | emite o token |
| GET | `/api/admin/financial-report` | público | admin | relatório gerencial com nomes de alunos |
| DELETE | `/api/users/:id` | público | admin | operação destrutiva de gestão de usuários |

## APIs deprecated
- **Legado:** callbacks aninhados (`src/AppManager.js:37-77`, `83-128`); o equivalente é `async`/`await` (finding AP-17).
- **Demais APIs:** nenhuma ocorrência de `new Buffer`, `url.parse`, `createCipher`, `substr` ou das formas antigas do Express no código.
- **Dependências transitivas:** `package-lock.json` marca pacotes como deprecated (por exemplo `glob`, `tar`, `rimraf`, `inflight`, `prebuild-install`); ver Observações. Avisos em execução serão conferidos na Fase 3.

## Observações
Fora do escopo desta refatoração:
- O pagamento é simulado (cartão que começa com `4` é aprovado); não há integração com gateway real.
- Os segredos de `utils.js` continuam no histórico do git. Se algum for real, precisa ser revogado.
- Não há limite de tentativas no login nem no checkout.
- O banco é em memória, então os dados se perdem a cada reinício.
- As dependências transitivas deprecated exigem atualização de versões e reteste próprios.
- Não há testes automatizados no projeto.

AP-02 (injeção) não foi encontrado, pois as consultas usam parâmetros. Não há rota do tipo AP-04 além da remoção, coberta em AP-05.

A Fase 3 muda o contrato: relatório e remoção passam a exigir token de admin, `pwd` passa a ser obrigatório no checkout e matrícula repetida responde 409.

```text
================================
Total: 17 findings
================================
```

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
