# Arquitetura alvo: MVC

Numa API, a "View" são as rotas e os serializadores: o que entra e o que sai em HTTP.

```
<raiz do código>/
  config/        leitura do ambiente, num lugar só
  models/        dados: esquema, consultas, invariantes de uma entidade
  services/      regras que envolvem mais de um model e as transações (só se houver)
  controllers/   fluxo de um caso de uso: validar entrada, chamar model/service, montar resposta
  routes/        URL e verbo -> controller, com o guard de acesso declarado
  middlewares/   autenticação, autorização, tratamento de erros
  <entrada>      composição: cria a app, a conexão e as dependências, registra rotas
```

Nomes e pastas seguem a convenção da linguagem (`controllers/` no Flask ou Express, pacotes no Spring,
`app/` no Rails). Projeto que já tem camadas é aproveitado: mova o que está no lugar errado em vez de
renomear tudo.

## Responsabilidades

| Camada | Faz | Não faz |
|---|---|---|
| Model | consulta, persistência, regra de uma entidade | conhecer HTTP, ler o ambiente |
| Service | orquestrar models, transação, regra entre entidades | conhecer HTTP |
| Controller | ler a requisição, validar, chamar, escolher o status | SQL, regra de negócio |
| Route | mapear URL para controller e declarar o guard | lógica |
| Middleware | o que vale para várias rotas | regra de um domínio |
| Config | ler e validar o ambiente | ter segredo padrão |
| Entrada | montar e iniciar | qualquer regra |

As dependências apontam para dentro: routes → controllers → services → models → banco. Model que
importa controller, ou controller que abre conexão, é violação.

## Regras que preservam o funcionamento

- Mesmo comando de inicialização, mesma porta padrão, mesmos caminhos e verbos.
- Mesmos nomes de campos nas requisições e respostas, salvo os removidos por segurança.
- Se o projeto lê configuração de `.env` na documentação, o código precisa carregar o `.env`.
- Banco, seed e migrações continuam funcionando a partir de uma instalação limpa.
- Prefira a biblioteca padrão e o que já é dependência do projeto. Dependência nova só quando não há
  alternativa razoável, com versão fixada no manifesto e no lockfile.
