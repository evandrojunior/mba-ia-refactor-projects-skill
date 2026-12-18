CAMPOS_PUBLICOS = ("id", "nome", "email", "tipo", "criado_em")


CAMPOS_LOGIN = ("id", "nome", "email", "tipo")


def serializar(row, campos=CAMPOS_PUBLICOS):
    """Única serialização de usuário. Nenhum conjunto de campos inclui a senha."""
    return {campo: row[campo] for campo in campos}


class UsuarioModel:
    def __init__(self, db):
        self._db = db

    def listar(self):
        return [serializar(row) for row in self._db.execute("SELECT * FROM usuarios")]

    def buscar_por_id(self, usuario_id):
        row = self._db.execute("SELECT * FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
        return serializar(row) if row else None

    def buscar_credenciais(self, email):
        """Registro completo, com o hash. Uso exclusivo da autenticação."""
        return self._db.execute("SELECT * FROM usuarios WHERE email = ?", (email,)).fetchone()

    def email_existe(self, email):
        return self._db.execute(
            "SELECT 1 FROM usuarios WHERE email = ? COLLATE NOCASE", (email,)
        ).fetchone() is not None

    def criar(self, nome, email, senha_hash, tipo):
        return self._db.execute(
            "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
            (nome, email, senha_hash, tipo),
        ).lastrowid

    def listar_senhas(self):
        return self._db.execute("SELECT id, senha FROM usuarios WHERE senha IS NOT NULL").fetchall()

    def atualizar_senha(self, usuario_id, senha_hash):
        self._db.execute("UPDATE usuarios SET senha = ? WHERE id = ?", (senha_hash, usuario_id))

    def contar_emails_duplicados(self):
        return self._db.execute(
            "SELECT COUNT(*) FROM (SELECT 1 FROM usuarios GROUP BY email COLLATE NOCASE HAVING COUNT(*) > 1)"
        ).fetchone()[0]

    def criar_indice_email(self):
        self._db.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_usuarios_email ON usuarios (email COLLATE NOCASE)"
        )

    def deletar_exceto_tipo(self, tipo):
        self._db.execute("DELETE FROM usuarios WHERE tipo IS NOT ?", (tipo,))
