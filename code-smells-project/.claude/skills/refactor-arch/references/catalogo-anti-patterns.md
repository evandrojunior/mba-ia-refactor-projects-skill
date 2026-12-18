# Catálogo de anti-patterns

## Severidade

- **CRITICAL:** falha grave de arquitetura ou segurança: impede o funcionamento correto, expõe dados
  sensíveis ou mistura todas as responsabilidades.
- **HIGH:** forte violação de MVC ou SOLID que dificulta manter e testar.
- **MEDIUM:** padronização, duplicação, desempenho moderado, validação ausente.
- **LOW:** legibilidade, nomes, números mágicos.

A severidade abaixo é o ponto de partida. Suba ou desça conforme o impacto real no projeto e diga por
quê na `Description`.

## Como usar

Percorra todas as entradas. "Itens mínimos" é o que a `Recommendation` precisa cobrir quando o problema
existe; adapte à stack e acrescente o que o código pedir.

## CRITICAL

### AP-01 Segredos e senhas no código
**Sinais:** literal atribuído a algo chamado `password`, `secret`, `key`, `token`; valor padrão de
reserva em leitura de ambiente (`getenv("X", "abc")`, `env.X || "abc"`); senhas em seed, fixtures,
`.env.example`, arquivos de requisição e README; chaves de gateway no fonte.
**Itens mínimos:** ler do ambiente; nenhum valor padrão para segredo ou senha; o mesmo para seed,
exemplos e documentação; sem a variável da senha, a conta privilegiada não é criada; contas de exemplo
sem variável recebem senha aleatória descartada; remover configuração que ninguém usa. Porta, host e
flags que não são segredo podem ter padrão.

### AP-02 Injeção
**Sinais:** SQL, comando de shell, caminho de arquivo ou código montado por concatenação ou
interpolação com dado externo; `eval`, `exec`.
**Itens mínimos:** parâmetros em **todas** as consultas, inclusive filtros dinâmicos e `LIKE`;
identificadores dinâmicos (ordenação, coluna) só de uma lista permitida.

### AP-03 God class / god file
**Sinais:** um arquivo ou classe com roteamento, regra de negócio e acesso a dados, ou vários domínios
sem relação.
**Itens mínimos:** separar por camada e por domínio conforme `arquitetura-mvc.md`; o arquivo original
deixa de existir ou vira só composição.

### AP-04 Endpoint perigoso
**Sinais:** rota que executa SQL, comando ou código recebido; rota que apaga ou recria o banco; console
de debug exposto.
**Itens mínimos:** execução arbitrária de SQL ou código é removida (a rota pode responder `410 Gone`);
operação administrativa destrutiva exige papel de admin.

### AP-05 Autenticação e autorização ausentes ou falsas
**Sinais:** rota que altera dados ou expõe dados pessoais sem verificação; login que não devolve
credencial, ou devolve token fixo, previsível ou que ninguém confere; `role` ou `is_admin` aceito do
corpo; recurso de outro usuário acessível por id.
**Itens mínimos:** matriz de acesso com todas as rotas; token assinado e com expiração, verificado em
cada requisição (usuário ainda existe e está ativo, papel lido do banco); chave vinda do ambiente, ou
aleatória por execução com aviso; papel nunca aceito de cadastro anônimo; checagem de dono; comparação
de assinatura em tempo constante; o último administrador ativo não pode ser removido nem rebaixado.

Níveis de acesso, como ponto de partida:

| Rota | Nível |
|---|---|
| login, cadastro próprio, health check | público |
| leitura de catálogo sem dado pessoal | público |
| criar, alterar ou apagar recursos do negócio | autenticado, com checagem de dono |
| dados pessoais de um usuário | dono ou admin |
| listar usuários, gerir usuários e papéis, relatórios gerenciais, operações destrutivas e administrativas | admin |

Uma rota de escrita só fica pública se o produto exigir, e o motivo vai na matriz.

### AP-06 Senha em claro ou hash fraco
**Sinais:** senha comparada direto com o armazenado; MD5, SHA-1, SHA-256 sem sal, base64 ou função
caseira.
**Itens mínimos:** KDF lenta com sal (bcrypt, scrypt, argon2 ou PBKDF2); seed também com hash;
verificação em tempo constante.

## HIGH

### AP-07 Dados sensíveis expostos
**Sinais:** senha, hash, chave, número de cartão em resposta, log ou mensagem de erro; health check que
devolve configuração.
**Itens mínimos:** serializar só campos permitidos; mascarar ou não registrar; health sem configuração.

### AP-08 Regra de negócio em rota ou controller
**Sinais:** cálculo, decisão de domínio ou SQL dentro do handler.
**Itens mínimos:** mover para model ou service; o handler só traduz HTTP.

### AP-09 Estado global mutável e acoplamento rígido
**Sinais:** conexão, cache ou contador global alterado por requisições; módulo que cria as próprias
dependências.
**Itens mínimos:** dependências recebidas por parâmetro ou construtor, montadas num ponto de
composição; estado por requisição.

### AP-10 Escrita em várias etapas sem proteção
**Sinais:** várias escritas relacionadas sem transação; transação em conexão compartilhada entre
requisições concorrentes; ler e depois gravar conforme o lido (estoque, saldo, unicidade).
**Itens mínimos:** transação atômica com rollback; transações serializadas ou uma conexão por
transação; restrição no banco (`UNIQUE`, `CHECK`) ou atualização condicional no lugar de
"confere e grava"; sem 500 sob requisições paralelas.

### AP-11 Modo debug ou erros detalhados em produção
**Sinais:** `debug=True`, stack trace ou mensagem da exceção na resposta.
**Itens mínimos:** desligado por padrão, ligado só por variável; resposta genérica e detalhe no log.

## MEDIUM

### AP-12 Consultas N+1
**Sinais:** consulta dentro de laço sobre o resultado de outra; carregamento preguiçoso acessado em
laço.
**Itens mínimos:** JOIN, `IN` ou carregamento antecipado; mesma resposta de antes.

### AP-13 Validação ausente ou incompleta
**Sinais:** corpo usado sem checar presença, tipo, faixa ou formato; quantidade ou valor negativo
aceito; id inexistente que vira 500 ou sucesso.
**Itens mínimos:** validar na entrada de cada rota de escrita: obrigatórios, tipos, faixas, formatos,
valores permitidos; 400 para entrada inválida, 404 para inexistente.

### AP-14 Duplicação
**Sinais:** mesmo bloco de validação, serialização ou consulta em vários lugares; mesma regra com
variações.
**Itens mínimos:** uma única implementação, usada por todos.

### AP-15 Tratamento de erros ausente ou disperso
**Sinais:** `try/except` genérico repetido, exceção engolida, erro ignorado em callback.
**Itens mínimos:** tratamento central; formato único de erro; nada engolido em silêncio.

### AP-16 Integridade referencial
**Sinais:** apagar registro e deixar filhos órfãos; cascata que apaga histórico (transações,
movimentações, registros de auditoria).
**Itens mínimos:** recusar com 409 ou desativar em vez de apagar; histórico nunca some em silêncio.

### AP-17 APIs deprecated
Veja a seção própria abaixo.

## LOW

### AP-18 Nomes ruins
Variáveis de uma letra ou abreviações opacas; nomes que mentem. Renomear sem mudar o contrato externo
(os nomes dos campos da API continuam).

### AP-19 Números e strings mágicos
Limites, taxas, status e papéis repetidos como literal. Extrair para constantes ou enum.

### AP-20 Código morto e logs soltos
Imports e módulos que ninguém usa, `print`/`console.log` como log. Remover o morto, usar o logger.

## APIs deprecated

Sempre verifique, e sempre diga o resultado no relatório, mesmo quando for "nenhuma encontrada".

1. Compare com a versão **instalada ou fixada** no manifesto. "Legado" (ainda suportado, com
   substituto recomendado), "deprecated" (avisa e vai sair) e "removido" são coisas diferentes; diga
   qual é.
2. A prova mais forte é o aviso em execução: na linha de base da Fase 3, rode com avisos ligados
   (`python -W always::DeprecationWarning`, `node --trace-deprecation`) e corrija o que aparecer.

| Stack | Obsoleto | Equivalente moderno |
|---|---|---|
| Python | `datetime.utcnow()`, `utcfromtimestamp()` | `datetime.now(timezone.utc)`, `fromtimestamp(t, timezone.utc)` |
| Python | módulos `imp`, `distutils` | `importlib`, `setuptools` |
| SQLAlchemy | `Model.query.get(id)` | `db.session.get(Model, id)` |
| SQLAlchemy | `Model.query`, `session.query` (legado) | `db.session.execute(select(...))` |
| Flask | `before_first_request`, `FLASK_ENV`, `JSONEncoder` | inicialização na factory, `--debug`, provider JSON |
| Node | `new Buffer()` | `Buffer.from`, `Buffer.alloc` |
| Node | `url.parse`, `querystring` (legado) | `new URL`, `URLSearchParams` |
| Node | `crypto.createCipher` | `crypto.createCipheriv` |
| Node | `util.isArray` e similares, `String.substr` (legado) | `Array.isArray`, `slice` |
| Express | `res.send(status)`, `res.json(obj, status)`, `app.del`, `req.param()` | `res.sendStatus`, `res.status().json()`, `app.delete`, `req.params`/`body`/`query` |
| JavaScript | callbacks aninhados em API que oferece Promise (legado) | `async`/`await` |
