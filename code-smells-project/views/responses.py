"""Helpers de resposta JSON consistentes (View).

Mantém o envelope legado `{"sucesso": True, "dados": ...}`/`{"sucesso": False, "erro": ...}`
para não quebrar consumidores existentes.
"""
from __future__ import annotations

from flask import jsonify


def ok(data=None, status: int = 200, message: str | None = None, **extra):
    payload: dict = {"sucesso": True}
    if data is not None:
        payload["dados"] = data
    if message is not None:
        payload["mensagem"] = message
    payload.update(extra)
    return jsonify(payload), status
