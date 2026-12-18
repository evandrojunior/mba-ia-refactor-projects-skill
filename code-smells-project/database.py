"""Conexão por requisição, transações e schema."""
import sqlite3
from contextlib import contextmanager

from flask import g

from constantes import PAPEL_CLIENTE, STATUS_PENDENTE

ESPERA_BLOQUEIO_SEGUNDOS = 30

SCHEMA = (
    """
    CREATE TABLE IF NOT EXISTS produtos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT,
        descricao TEXT,
        preco REAL,
        estoque INTEGER,
        categoria TEXT,
        ativo INTEGER DEFAULT 1,
        criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """,
    f"""
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT,
        email TEXT,
        senha TEXT,
        tipo TEXT DEFAULT '{PAPEL_CLIENTE}',
        criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """,
    f"""
    CREATE TABLE IF NOT EXISTS pedidos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        usuario_id INTEGER REFERENCES usuarios(id),
        status TEXT DEFAULT '{STATUS_PENDENTE}',
        total REAL,
        criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS itens_pedido (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        pedido_id INTEGER REFERENCES pedidos(id),
        produto_id INTEGER REFERENCES produtos(id),
        quantidade INTEGER,
        preco_unitario REAL
    )
    """,
)


class Database:
    def __init__(self, path):
        self._path = path

    def init_app(self, app):
        app.teardown_appcontext(self._fechar)

    def connection(self):
        if "db" not in g:
            # isolation_level=None: cada comando é confirmado sozinho, salvo dentro de transaction()
            conn = sqlite3.connect(self._path, timeout=ESPERA_BLOQUEIO_SEGUNDOS, isolation_level=None)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON")
            g.db = conn
        return g.db

    def execute(self, sql, params=()):
        return self.connection().execute(sql, params)

    @contextmanager
    def transaction(self):
        conn = self.connection()
        conn.execute("BEGIN IMMEDIATE")
        try:
            yield
            conn.execute("COMMIT")
        except BaseException:
            conn.execute("ROLLBACK")
            raise

    def criar_schema(self):
        for comando in SCHEMA:
            self.execute(comando)

    def ping(self):
        self.execute("SELECT 1")

    def _fechar(self, _erro=None):
        conn = g.pop("db", None)
        if conn is not None:
            conn.close()
