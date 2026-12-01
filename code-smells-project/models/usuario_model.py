"""Repositório de usuários.

Segurança: senhas são gravadas/comparadas como HASH (services.security_service),
nunca em texto plano, e o DTO público NUNCA contém `senha` — eliminando o vazamento
de credenciais por GET /usuarios e /usuarios/<id>.
"""
from __future__ import annotations

from database import get_db
from middlewares.errors import ConflictError, NotFoundError, UnauthorizedError
from services import security_service


def _public_dict(row) -> dict:
    # Campos seguros para exposição. `senha` é intencionalmente omitida.
    return {
        "id": row["id"],
        "nome": row["nome"],
        "email": row["email"],
        "tipo": row["tipo"],
        "criado_em": row["criado_em"],
    }


def list_all() -> list[dict]:
    db = get_db()
    rows = db.execute("SELECT id, nome, email, tipo, criado_em FROM usuarios ORDER BY id").fetchall()
    return [_public_dict(r) for r in rows]


def get_by_id(user_id: int) -> dict:
    db = get_db()
    row = db.execute(
        "SELECT id, nome, email, tipo, criado_em FROM usuarios WHERE id = ?", (user_id,)
    ).fetchone()
    if row is None:
        raise NotFoundError("Usuário não encontrado")
    return _public_dict(row)


def _find_by_email(email: str):
    db = get_db()
    return db.execute(
        "SELECT id, nome, email, senha, tipo, criado_em FROM usuarios WHERE email = ?",
        (email,),
    ).fetchone()


def authenticate(email: str, senha: str) -> dict:
    """Verifica a senha contra o HASH e emite um token assinado (HMAC)."""
    row = _find_by_email(email)
    if row is None or not security_service.verify_password(row["senha"], senha):
        # Mensagem genérica para não vazar qual campo falhou / timing.
        raise UnauthorizedError("Email ou senha inválidos")
    public = _public_dict(row)
    public["token"] = security_service.create_token(row["id"], row["tipo"])
    public["token_ttl"] = 3600
    return public


def create(data: dict) -> dict:
    db = get_db()
    existe = db.execute("SELECT id FROM usuarios WHERE email = ?", (data["email"],)).fetchone()
    if existe is not None:
        raise ConflictError("Email já cadastrado")
    hashed = security_service.hash_password(data["senha"])
    cur = db.execute(
        "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
        (data["nome"], data["email"], hashed, data["tipo"]),
    )
    db.commit()
    return {"id": cur.lastrowid}
