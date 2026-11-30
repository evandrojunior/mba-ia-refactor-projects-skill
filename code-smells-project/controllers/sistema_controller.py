import logging

from config.constants import APP_VERSION
from database.db import reset_data
from models.pedido_model import PedidoModel
from models.produto_model import ProdutoModel
from models.usuario_model import UsuarioModel

logger = logging.getLogger(__name__)


class SistemaController:
    def __init__(self, get_db):
        self._get_db = get_db

    def health(self):
        db = self._get_db()
        db.execute("SELECT 1")
        return {
            "status": "ok",
            "database": "connected",
            "counts": {
                "produtos": ProdutoModel(db).contar(),
                "usuarios": UsuarioModel(db).contar(),
                "pedidos": PedidoModel(db).contar(),
            },
            "versao": APP_VERSION,
        }

    def resetar_banco(self):
        reset_data(self._get_db())
        logger.warning("Banco de dados resetado")
