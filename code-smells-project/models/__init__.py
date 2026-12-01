"""Pacote `models`: camada de dados e domínio (entidades + persistência).

Cada módulo é um repositório por domínio (`produto_model`, `usuario_model`,
`pedido_model`, `relatorio_model`). Regras:
  * SQL SEMPRE parametrizado (`?`), nunca concatenação de string;
  * multi-escritas dentro de `with db:` (transação atômica);
  * DTOs públicos NUNCA expõem `senha`/segredos;
  * nenhuma dependência de HTTP (sem `request`/`jsonify`/status).
"""
