"""Camada de acesso a dados (Data Layer / Repositório base).

Responsável por:
  * criar a conexão SQLite com integridade referencial (PRAGMA foreign_keys=ON);
  * expor uma conexão por request (Flask `g`), fechada no `teardown_appcontext`
    (substitui o antigo singleton global mutável `db_connection`);
  * inicializar o schema e o seed de forma idempotente.

Não contém regra de negócio nem HTTP.
"""
from __future__ import annotations

import logging
import sqlite3
from contextlib import closing

from flask import g

from config.settings import settings
from services import security_service

logger = logging.getLogger("loja.database")

# Schema com integridade referencial (FOREIGN KEYs + cascade para evitar órfãos).
_SCHEMA = [
    """
    CREATE TABLE IF NOT EXISTS produtos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        descricao TEXT,
        preco REAL NOT NULL,
        estoque INTEGER NOT NULL,
        categoria TEXT,
        ativo INTEGER DEFAULT 1,
        criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        senha TEXT NOT NULL,
        tipo TEXT DEFAULT 'cliente',
        criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS pedidos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        usuario_id INTEGER NOT NULL,
        status TEXT DEFAULT 'pendente',
        total REAL DEFAULT 0,
        criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS itens_pedido (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        pedido_id INTEGER NOT NULL,
        produto_id INTEGER NOT NULL,
        quantidade INTEGER NOT NULL,
        preco_unitario REAL NOT NULL,
        FOREIGN KEY (pedido_id) REFERENCES pedidos(id) ON DELETE CASCADE,
        FOREIGN KEY (produto_id) REFERENCES produtos(id) ON DELETE CASCADE
    )
    """,
]

_SEED_PRODUTOS = [
    ("Notebook Gamer", "Notebook potente para jogos", 5999.99, 10, "informatica"),
    ("Mouse Wireless", "Mouse sem fio ergonômico", 89.90, 50, "informatica"),
    ("Teclado Mecânico", "Teclado mecânico RGB", 299.90, 30, "informatica"),
    ("Monitor 27''", "Monitor 27 polegadas 144hz", 1899.90, 15, "informatica"),
    ("Headset Gamer", "Headset com microfone", 199.90, 25, "informatica"),
    ("Cadeira Gamer", "Cadeira ergonômica", 1299.90, 8, "moveis"),
    ("Webcam HD", "Webcam 1080p", 249.90, 20, "informatica"),
    ("Hub USB", "Hub USB 3.0 7 portas", 79.90, 40, "informatica"),
    ("SSD 1TB", "SSD NVMe 1TB", 449.90, 35, "informatica"),
    ("Camiseta Dev", "Camiseta estampa código", 59.90, 100, "vestuario"),
]

# Senhas em texto plano do seed original, agora gravadas como HASH adaptativo.
_SEED_USUARIOS = [
    ("Admin", "admin@loja.com", "admin123", "admin"),
    ("João Silva", "joao@email.com", "123456", "cliente"),
    ("Maria Santos", "maria@email.com", "senha123", "cliente"),
]


def connect(db_path: str = None) -> sqlite3.Connection:
    """Cria uma conexão SQLite com integridade referencial habilitada."""
    path = db_path or settings.DB_PATH
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def get_db() -> sqlite3.Connection:
    """Retorna a conexão do request atual (escopo de `g`), criando se necessário."""
    if "db" not in g:
        g.db = connect()
    return g.db


def close_db(_exception=None) -> None:
    """Fecha a conexão do request no final do ciclo de vida (teardown)."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def _create_tables(conn: sqlite3.Connection) -> None:
    for statement in _SCHEMA:
        conn.execute(statement)


def _seed(conn: sqlite3.Connection) -> None:
    existente = conn.execute("SELECT COUNT(*) FROM produtos").fetchone()[0]
    if existente > 0:
        return
    for produto in _SEED_PRODUTOS:
        conn.execute(
            "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) "
            "VALUES (?, ?, ?, ?, ?)",
            produto,
        )
    for (nome, email, senha, tipo) in _SEED_USUARIOS:
        conn.execute(
            "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
            (nome, email, security_service.hash_password(senha), tipo),
        )
    conn.commit()


def init_db(db_path: str = None) -> None:
    """Cria/verifica o schema e faz o seed de forma idempotente (chamado no boot)."""
    with closing(connect(db_path)) as conn:
        with conn:
            _create_tables(conn)
            _seed(conn)
    logger.info("Banco inicializado em %s", settings.DB_PATH)
