"""Serviço de notificação (cross-cutting).

Substitui os `print("ENVIANDO EMAIL/SMS/PUSH ...")` espalhados pelos handlers
por um ponto único, com logging estruturado e SEM segredos/PII sensíveis.
Em produção, este módulo viria a delegar a um provedor real (SMTP/queue).
"""
from __future__ import annotations

import logging

logger = logging.getLogger("loja.notifications")


def notify_new_order(order_id, user_id) -> None:
    logger.info(
        "Pedido %s criado para usuario %s (notificacoes de e-mail/SMS/push enfileiradas)",
        order_id,
        user_id,
    )


def notify_status_change(order_id, status) -> None:
    logger.info(
        "Pedido %s alterado para status '%s' (notificacao enfileirada)",
        order_id,
        status,
    )
