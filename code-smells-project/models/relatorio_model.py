"""Repositório/agregação de relatório de vendas.

A leitura é parametrizada e o cálculo de desconto usa as faixas centralizadas
em `config.settings.DISCOUNT_TIERS` (elimina números mágicos — padrão 10).
"""
from __future__ import annotations

from config.settings import settings
from database import get_db


def build() -> dict:
    db = get_db()
    total_pedidos = db.execute("SELECT COUNT(*) AS c FROM pedidos").fetchone()["c"]
    faturamento = db.execute("SELECT COALESCE(SUM(total), 0) AS s FROM pedidos").fetchone()["s"] or 0
    pendentes = db.execute("SELECT COUNT(*) AS c FROM pedidos WHERE status = ?", ("pendente",)).fetchone()["c"]
    aprovados = db.execute("SELECT COUNT(*) AS c FROM pedidos WHERE status = ?", ("aprovado",)).fetchone()["c"]
    cancelados = db.execute("SELECT COUNT(*) AS c FROM pedidos WHERE status = ?", ("cancelado",)).fetchone()["c"]

    desconto = 0
    for minimo, fracao in settings.DISCOUNT_TIERS:
        if faturamento > minimo:
            desconto = faturamento * fracao
            break

    return {
        "total_pedidos": total_pedidos,
        "faturamento_bruto": round(faturamento, 2),
        "desconto_aplicavel": round(desconto, 2),
        "faturamento_liquido": round(faturamento - desconto, 2),
        "pedidos_pendentes": pendentes,
        "pedidos_aprovados": aprovados,
        "pedidos_cancelados": cancelados,
        "ticket_medio": round(faturamento / total_pedidos, 2) if total_pedidos > 0 else 0,
    }
