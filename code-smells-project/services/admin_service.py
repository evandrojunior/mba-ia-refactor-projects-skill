import logging

from constantes import PAPEL_ADMIN

logger = logging.getLogger(__name__)


class AdminService:
    def __init__(self, db, pedidos, produtos, usuarios):
        self._db = db
        self._pedidos = pedidos
        self._produtos = produtos
        self._usuarios = usuarios

    def resetar_banco(self):
        """Apaga os dados do negócio e preserva as contas de administrador."""
        with self._db.transaction():
            self._pedidos.deletar_todos()
            self._produtos.deletar_todos()
            self._usuarios.deletar_exceto_tipo(PAPEL_ADMIN)
        logger.warning("Banco de dados resetado")
