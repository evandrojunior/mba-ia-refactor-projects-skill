# Análise de projeto (Fase 1)

## Linguagem e framework

Decida pelo manifesto e confirme pelos imports. A versão vem do manifesto ou do lockfile; se não
houver, escreva "versão não fixada".

| Manifesto | Linguagem | Onde procurar o framework |
|---|---|---|
| `requirements.txt`, `pyproject.toml`, `Pipfile` | Python | `flask`, `django`, `fastapi` |
| `package.json` | JavaScript / TypeScript | `express`, `fastify`, `koa`, `@nestjs/*` |
| `pom.xml`, `build.gradle` | Java / Kotlin | `spring-boot`, `quarkus` |
| `go.mod` | Go | `gin`, `echo`, `chi`, `net/http` |
| `Gemfile` | Ruby | `rails`, `sinatra` |
| `composer.json` | PHP | `laravel`, `symfony` |
| `*.csproj` | C# | ASP.NET Core |

Sem manifesto, use extensões e imports e diga que a detecção foi por eles.

## Banco de dados

Procure o driver ou ORM (`sqlite3`, `pg`, `mysql`, SQLAlchemy, Sequelize, Prisma, ActiveRecord), a
string de conexão e o esquema (`CREATE TABLE`, classes de modelo, migrations). Liste as tabelas pelo
esquema real, não pelos nomes que aparecem nas rotas.

## Domínio

Deduza pelas entidades e rotas, em uma linha: o que o sistema faz e para quem. Não copie a descrição do
README sem conferir no código.

## Arquitetura atual

Descreva o que existe, sem elogiar nomes de pasta:

- **Monolítica:** um ou poucos arquivos misturam rota, regra e acesso a dados.
- **Separada só na aparência:** há pastas `models/`, `routes/`, `services/`, mas a regra de negócio e
  as consultas estão nas rotas, ou há camadas que ninguém importa.
- **Em camadas:** as dependências apontam numa direção só. Diga o que ainda viola.

Para cada camada declarada, verifique quem a importa. Código que ninguém importa é achado, não camada.

## Inventário

- **Source files:** arquivos de código analisados (sem dependências, lockfiles, gerados e `.claude/`).
  Conte com um comando, não de cabeça, e informe também as linhas.
- **Rotas:** método e caminho de cada uma. O framework sabe listá-las (`app.url_map` no Flask,
  `rails routes`, a pilha do router no Express), mas na Fase 1 basta ler o código, sem executar nada.
- **Como inicia:** comando, porta, variáveis de ambiente lidas, passos de seed.
