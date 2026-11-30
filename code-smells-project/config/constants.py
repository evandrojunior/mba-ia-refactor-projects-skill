"""Constantes de domínio (antes espalhadas como números/strings mágicos)."""

APP_VERSION = "1.0.0"

CATEGORIAS_VALIDAS = ["informatica", "moveis", "vestuario", "geral", "eletronicos", "livros"]
CATEGORIA_PADRAO = "geral"

NOME_PRODUTO_MIN = 2
NOME_PRODUTO_MAX = 200

STATUS_PEDIDO_VALIDOS = ["pendente", "aprovado", "enviado", "entregue", "cancelado"]
STATUS_PEDIDO_INICIAL = "pendente"
STATUS_PEDIDO_CANCELADO = "cancelado"

TIPO_USUARIO_ADMIN = "admin"
TIPO_USUARIO_CLIENTE = "cliente"

# (faturamento mínimo exclusivo, percentual de desconto) — do maior para o menor
DISCOUNT_TIERS = [(10000, 0.10), (5000, 0.05), (1000, 0.02)]

TOKEN_TTL_SECONDS = 8 * 60 * 60
