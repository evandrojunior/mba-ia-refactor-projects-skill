CAMPOS = ("id", "nome", "descricao", "preco", "estoque", "categoria", "ativo", "criado_em")


def serializar(row):
    return {campo: row[campo] for campo in CAMPOS}


class ProdutoModel:
    def __init__(self, db):
        self._db = db

    def listar(self):
        return [serializar(row) for row in self._db.execute("SELECT * FROM produtos")]

    def buscar_por_id(self, produto_id):
        row = self._db.execute("SELECT * FROM produtos WHERE id = ?", (produto_id,)).fetchone()
        return serializar(row) if row else None

    def buscar(self, termo, categoria=None, preco_min=None, preco_max=None):
        sql = "SELECT * FROM produtos WHERE 1=1"
        params = []
        if termo:
            sql += " AND (nome LIKE ? OR descricao LIKE ?)"
            params += [f"%{termo}%", f"%{termo}%"]
        if categoria:
            sql += " AND categoria = ?"
            params.append(categoria)
        if preco_min:
            sql += " AND preco >= ?"
            params.append(preco_min)
        if preco_max:
            sql += " AND preco <= ?"
            params.append(preco_max)
        return [serializar(row) for row in self._db.execute(sql, params)]

    def contar(self):
        return self._db.execute("SELECT COUNT(*) FROM produtos").fetchone()[0]

    def criar(self, nome, descricao, preco, estoque, categoria):
        return self._db.execute(
            "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) VALUES (?, ?, ?, ?, ?)",
            (nome, descricao, preco, estoque, categoria),
        ).lastrowid

    def atualizar(self, produto_id, nome, descricao, preco, estoque, categoria):
        return self._db.execute(
            "UPDATE produtos SET nome = ?, descricao = ?, preco = ?, estoque = ?, categoria = ? WHERE id = ?",
            (nome, descricao, preco, estoque, categoria, produto_id),
        ).rowcount > 0

    def baixar_estoque(self, produto_id, quantidade):
        """Baixa condicional: devolve False se não houver estoque suficiente."""
        return self._db.execute(
            "UPDATE produtos SET estoque = estoque - ? WHERE id = ? AND estoque >= ?",
            (quantidade, produto_id, quantidade),
        ).rowcount > 0

    def tem_pedidos(self, produto_id):
        return self._db.execute(
            "SELECT 1 FROM itens_pedido WHERE produto_id = ? LIMIT 1", (produto_id,)
        ).fetchone() is not None

    def deletar(self, produto_id):
        self._db.execute("DELETE FROM produtos WHERE id = ?", (produto_id,))

    def deletar_todos(self):
        self._db.execute("DELETE FROM produtos")
