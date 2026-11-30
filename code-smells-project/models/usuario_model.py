from config.constants import TIPO_USUARIO_CLIENTE


class UsuarioModel:
    def __init__(self, db):
        self.db = db

    @staticmethod
    def to_dict(row):
        """Representação pública: nunca inclui senha/hash."""
        return {
            "id": row["id"],
            "nome": row["nome"],
            "email": row["email"],
            "tipo": row["tipo"],
            "criado_em": row["criado_em"],
        }

    def listar(self):
        rows = self.db.execute("SELECT id, nome, email, tipo, criado_em FROM usuarios").fetchall()
        return [self.to_dict(row) for row in rows]

    def buscar_por_id(self, usuario_id):
        row = self.db.execute(
            "SELECT id, nome, email, tipo, criado_em FROM usuarios WHERE id = ?", (usuario_id,)
        ).fetchone()
        return self.to_dict(row) if row else None

    def existe(self, usuario_id):
        return self.db.execute("SELECT 1 FROM usuarios WHERE id = ?", (usuario_id,)).fetchone() is not None

    def listar_credenciais_por_email(self, email):
        """Uso interno da autenticação: devolve linhas com o hash armazenado."""
        return self.db.execute(
            "SELECT id, nome, email, senha, tipo, criado_em FROM usuarios WHERE email = ?", (email,)
        ).fetchall()

    def criar(self, nome, email, senha_hash, tipo=TIPO_USUARIO_CLIENTE):
        with self.db:
            cursor = self.db.execute(
                "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
                (nome, email, senha_hash, tipo),
            )
        return cursor.lastrowid

    def atualizar_senha(self, usuario_id, senha_hash):
        with self.db:
            self.db.execute("UPDATE usuarios SET senha = ? WHERE id = ?", (senha_hash, usuario_id))

    def contar(self):
        return self.db.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0]
