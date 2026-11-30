from config.constants import STATUS_PEDIDO_CANCELADO, STATUS_PEDIDO_INICIAL
from errors import NotFoundError, ValidationError

PRODUTO_DESCONHECIDO = "Desconhecido"

SELECT_PEDIDOS_COM_ITENS = """
    SELECT p.id, p.usuario_id, p.status, p.total, p.criado_em,
           i.id AS item_id, i.produto_id, i.quantidade, i.preco_unitario,
           pr.nome AS produto_nome
    FROM pedidos p
    LEFT JOIN itens_pedido i ON i.pedido_id = p.id
    LEFT JOIN produtos pr ON pr.id = i.produto_id
"""


class PedidoModel:
    def __init__(self, db):
        self.db = db

    @staticmethod
    def _agrupar_pedidos(rows):
        """Agrupa as linhas do JOIN (1 query) em pedidos com seus itens."""
        pedidos = {}
        for row in rows:
            pedido = pedidos.get(row["id"])
            if pedido is None:
                pedido = {
                    "id": row["id"],
                    "usuario_id": row["usuario_id"],
                    "status": row["status"],
                    "total": row["total"],
                    "criado_em": row["criado_em"],
                    "itens": [],
                }
                pedidos[row["id"]] = pedido
            if row["item_id"] is not None:
                pedido["itens"].append({
                    "produto_id": row["produto_id"],
                    "produto_nome": row["produto_nome"] or PRODUTO_DESCONHECIDO,
                    "quantidade": row["quantidade"],
                    "preco_unitario": row["preco_unitario"],
                })
        return list(pedidos.values())

    def listar_todos(self):
        rows = self.db.execute(SELECT_PEDIDOS_COM_ITENS + " ORDER BY p.id, i.id").fetchall()
        return self._agrupar_pedidos(rows)

    def listar_por_usuario(self, usuario_id):
        rows = self.db.execute(
            SELECT_PEDIDOS_COM_ITENS + " WHERE p.usuario_id = ? ORDER BY p.id, i.id", (usuario_id,)
        ).fetchall()
        return self._agrupar_pedidos(rows)

    def criar(self, usuario_id, itens):
        """Cria pedido + itens e baixa estoque em uma única transação (rollback em qualquer erro)."""
        produto_ids = sorted({item["produto_id"] for item in itens})
        placeholders = ",".join("?" for _ in produto_ids)
        rows = self.db.execute(
            f"SELECT id, nome, preco, estoque FROM produtos WHERE id IN ({placeholders})", produto_ids
        ).fetchall()
        produtos = {row["id"]: row for row in rows}

        quantidade_por_produto = {}
        total = 0
        for item in itens:
            produto = produtos.get(item["produto_id"])
            if produto is None:
                raise ValidationError(f"Produto {item['produto_id']} não encontrado")
            quantidade_por_produto[item["produto_id"]] = (
                quantidade_por_produto.get(item["produto_id"], 0) + item["quantidade"]
            )
            if produto["estoque"] < quantidade_por_produto[item["produto_id"]]:
                raise ValidationError(f"Estoque insuficiente para {produto['nome']}")
            total = total + (produto["preco"] * item["quantidade"])

        with self.db:  # commit em sucesso, rollback em exceção
            cursor = self.db.execute(
                "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, ?, ?)",
                (usuario_id, STATUS_PEDIDO_INICIAL, total),
            )
            pedido_id = cursor.lastrowid

            for item in itens:
                produto = produtos[item["produto_id"]]
                self.db.execute(
                    "INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) "
                    "VALUES (?, ?, ?, ?)",
                    (pedido_id, item["produto_id"], item["quantidade"], produto["preco"]),
                )
                # UPDATE condicional: evita estoque negativo em requisições concorrentes
                atualizado = self.db.execute(
                    "UPDATE produtos SET estoque = estoque - ? WHERE id = ? AND estoque >= ?",
                    (item["quantidade"], item["produto_id"], item["quantidade"]),
                )
                if atualizado.rowcount == 0:
                    raise ValidationError(f"Estoque insuficiente para {produto['nome']}")

        return {"pedido_id": pedido_id, "total": total}

    def atualizar_status(self, pedido_id, novo_status):
        """Atualiza o status; ao cancelar pela primeira vez, devolve o estoque dos itens."""
        pedido = self.db.execute("SELECT id, status FROM pedidos WHERE id = ?", (pedido_id,)).fetchone()
        if pedido is None:
            raise NotFoundError("Pedido não encontrado")

        with self.db:
            self.db.execute("UPDATE pedidos SET status = ? WHERE id = ?", (novo_status, pedido_id))
            if novo_status == STATUS_PEDIDO_CANCELADO and pedido["status"] != STATUS_PEDIDO_CANCELADO:
                self.db.execute(
                    "UPDATE produtos SET estoque = estoque + "
                    "(SELECT COALESCE(SUM(i.quantidade), 0) FROM itens_pedido i "
                    " WHERE i.pedido_id = ? AND i.produto_id = produtos.id) "
                    "WHERE id IN (SELECT produto_id FROM itens_pedido WHERE pedido_id = ?)",
                    (pedido_id, pedido_id),
                )

    def estatisticas(self):
        """Agregados do relatório em uma única query."""
        row = self.db.execute(
            """
            SELECT COUNT(*) AS total_pedidos,
                   COALESCE(SUM(total), 0) AS faturamento,
                   COALESCE(SUM(CASE WHEN status = 'pendente' THEN 1 ELSE 0 END), 0) AS pendentes,
                   COALESCE(SUM(CASE WHEN status = 'aprovado' THEN 1 ELSE 0 END), 0) AS aprovados,
                   COALESCE(SUM(CASE WHEN status = 'cancelado' THEN 1 ELSE 0 END), 0) AS cancelados
            FROM pedidos
            """
        ).fetchone()
        return dict(row)

    def contar(self):
        return self.db.execute("SELECT COUNT(*) FROM pedidos").fetchone()[0]
