VERSAO = "1.0.0"

PAPEL_ADMIN = "admin"
PAPEL_CLIENTE = "cliente"

ADMIN_EMAIL = "admin@loja.com"

CATEGORIA_PADRAO = "geral"
CATEGORIAS = ("informatica", "moveis", "vestuario", CATEGORIA_PADRAO, "eletronicos", "livros")

NOME_PRODUTO_MIN = 2
NOME_PRODUTO_MAX = 200
INTEIRO_MAXIMO = 2**63 - 1

STATUS_PENDENTE = "pendente"
STATUS_APROVADO = "aprovado"
STATUS_ENVIADO = "enviado"
STATUS_ENTREGUE = "entregue"
STATUS_CANCELADO = "cancelado"
STATUS_PEDIDO = (STATUS_PENDENTE, STATUS_APROVADO, STATUS_ENVIADO, STATUS_ENTREGUE, STATUS_CANCELADO)

# (faturamento acima de, taxa de desconto), da maior faixa para a menor
FAIXAS_DESCONTO = ((10000, 0.1), (5000, 0.05), (1000, 0.02))
