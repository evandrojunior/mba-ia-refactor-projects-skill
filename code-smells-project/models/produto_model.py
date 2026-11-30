from config.constants import CATEGORIA_PADRAO

COLUNAS = "id, nome, descricao, preco, estoque, categoria, ativo, criado_em"


class ProdutoModel:
    def __init__(self, db):
        self.db = db

    @staticmethod
    def to_dict(row):
        return {
            "id": row["id"],
            "nome": row["nome"],
            "descricao": row["descricao"],
            "preco": row["preco"],
            "estoque": row["estoque"],
            "categoria": row["categoria"],
            "ativo": row["ativo"],
            "criado_em": row["criado_em"],
        }

    def listar(self):
        rows = self.db.execute(f"SELECT {COLUNAS} FROM produtos").fetchall()
        return [self.to_dict(row) for row in rows]

    def buscar_por_id(self, produto_id):
        row = self.db.execute(f"SELECT {COLUNAS} FROM produtos WHERE id = ?", (produto_id,)).fetchone()
        return self.to_dict(row) if row else None

    def criar(self, nome, descricao, preco, estoque, categoria=CATEGORIA_PADRAO):
        with self.db:
            cursor = self.db.execute(
                "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) VALUES (?, ?, ?, ?, ?)",
                (nome, descricao, preco, estoque, categoria),
            )
        return cursor.lastrowid

    def atualizar(self, produto_id, nome, descricao, preco, estoque, categoria):
        with self.db:
            self.db.execute(
                "UPDATE produtos SET nome = ?, descricao = ?, preco = ?, estoque = ?, categoria = ? WHERE id = ?",
                (nome, descricao, preco, estoque, categoria, produto_id),
            )

    def deletar(self, produto_id):
        with self.db:
            self.db.execute("DELETE FROM produtos WHERE id = ?", (produto_id,))

    def buscar(self, termo=None, categoria=None, preco_min=None, preco_max=None):
        condicoes = ["1=1"]
        params = []
        if termo:
            condicoes.append("(nome LIKE ? OR descricao LIKE ?)")
            params.extend([f"%{termo}%", f"%{termo}%"])
        if categoria:
            condicoes.append("categoria = ?")
            params.append(categoria)
        if preco_min is not None:
            condicoes.append("preco >= ?")
            params.append(preco_min)
        if preco_max is not None:
            condicoes.append("preco <= ?")
            params.append(preco_max)

        query = f"SELECT {COLUNAS} FROM produtos WHERE " + " AND ".join(condicoes)
        rows = self.db.execute(query, tuple(params)).fetchall()
        return [self.to_dict(row) for row in rows]

    def contar(self):
        return self.db.execute("SELECT COUNT(*) FROM produtos").fetchone()[0]
