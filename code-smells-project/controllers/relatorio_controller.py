from models.pedido_model import PedidoModel
from services.relatorio_service import montar_relatorio_vendas


class RelatorioController:
    def __init__(self, get_db):
        self._get_db = get_db

    def vendas(self):
        return montar_relatorio_vendas(PedidoModel(self._get_db()).estatisticas())
