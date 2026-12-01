"""Pacote `views`: camada de apresentação/roteamento (View no MVC REST).

Cada `*_routes.py` é um Blueprint com rota + parsing de request + delegação ao
controller. A formatação de resposta JSON consistente está em `responses.py`.
NENHUM SQL, hashing ou regra de negócio vive aqui.
"""
