PRODUTO_DESCONHECIDO = "Desconhecido"


class PedidoModel:
    def __init__(self, db):
        self._db = db

    def listar(self, usuario_id=None):
        """Pedidos com itens em duas consultas, qualquer que seja o volume."""
        filtro, params = ("", ()) if usuario_id is None else (" WHERE usuario_id = ?", (usuario_id,))

        pedidos = {}
        for row in self._db.execute("SELECT * FROM pedidos" + filtro + " ORDER BY id", params):
            pedidos[row["id"]] = {
                "id": row["id"],
                "usuario_id": row["usuario_id"],
                "status": row["status"],
                "total": row["total"],
                "criado_em": row["criado_em"],
                "itens": [],
            }

        itens = self._db.execute(
            "SELECT i.pedido_id, i.produto_id, i.quantidade, i.preco_unitario, "
            "p.id AS produto_existente, p.nome AS produto_nome "
            "FROM itens_pedido i LEFT JOIN produtos p ON p.id = i.produto_id "
            "WHERE i.pedido_id IN (SELECT id FROM pedidos" + filtro + ") ORDER BY i.id",
            params,
        )
        for item in itens:
            pedido = pedidos.get(item["pedido_id"])
            if pedido is None:
                continue
            existe = item["produto_existente"] is not None
            pedido["itens"].append({
                "produto_id": item["produto_id"],
                "produto_nome": item["produto_nome"] if existe else PRODUTO_DESCONHECIDO,
                "quantidade": item["quantidade"],
                "preco_unitario": item["preco_unitario"],
            })
        return list(pedidos.values())

    def criar(self, usuario_id, status, total):
        return self._db.execute(
            "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, ?, ?)",
            (usuario_id, status, total),
        ).lastrowid

    def adicionar_item(self, pedido_id, produto_id, quantidade, preco_unitario):
        self._db.execute(
            "INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) VALUES (?, ?, ?, ?)",
            (pedido_id, produto_id, quantidade, preco_unitario),
        )

    def atualizar_status(self, pedido_id, status):
        return self._db.execute(
            "UPDATE pedidos SET status = ? WHERE id = ?", (status, pedido_id)
        ).rowcount > 0

    def resumo_vendas(self):
        """(quantidade, faturamento, contagem por status)."""
        total, faturamento = self._db.execute("SELECT COUNT(*), SUM(total) FROM pedidos").fetchone()
        por_status = dict(
            self._db.execute("SELECT status, COUNT(*) FROM pedidos GROUP BY status").fetchall()
        )
        return total, faturamento, por_status

    def deletar_todos(self):
        self._db.execute("DELETE FROM itens_pedido")
        self._db.execute("DELETE FROM pedidos")
