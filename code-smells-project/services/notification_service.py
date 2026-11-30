"""Notificações (simuladas via log estruturado; sem dados sensíveis)."""
import logging

logger = logging.getLogger("notificacoes")


class NotificationService:
    def pedido_criado(self, pedido_id, usuario_id):
        logger.info("EMAIL: pedido %s criado para usuario %s", pedido_id, usuario_id)
        logger.info("SMS: pedido %s recebido", pedido_id)
        logger.info("PUSH: novo pedido %s recebido pelo sistema", pedido_id)

    def status_alterado(self, pedido_id, novo_status):
        if novo_status == "aprovado":
            logger.info("Pedido %s aprovado; preparar envio", pedido_id)
        elif novo_status == "cancelado":
            logger.info("Pedido %s cancelado; estoque devolvido", pedido_id)
