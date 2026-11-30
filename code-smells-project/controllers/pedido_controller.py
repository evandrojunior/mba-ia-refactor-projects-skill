from config.constants import TIPO_USUARIO_ADMIN
from errors import ForbiddenError, NotFoundError
from models.pedido_model import PedidoModel
from models.usuario_model import UsuarioModel


def _pode_acessar(usuario_atual, usuario_id):
    return usuario_atual["tipo"] == TIPO_USUARIO_ADMIN or usuario_atual["id"] == usuario_id


class PedidoController:
    def __init__(self, get_db, notification_service):
        self._get_db = get_db
        self._notifications = notification_service

    def _model(self):
        return PedidoModel(self._get_db())

    def criar(self, usuario_id, itens, usuario_atual):
        if not _pode_acessar(usuario_atual, usuario_id):
            raise ForbiddenError("Não é permitido criar pedido para outro usuário")
        if not UsuarioModel(self._get_db()).existe(usuario_id):
            raise NotFoundError("Usuário não encontrado")
        resultado = self._model().criar(usuario_id, itens)
        self._notifications.pedido_criado(resultado["pedido_id"], usuario_id)
        return resultado

    def listar_todos(self):
        return self._model().listar_todos()

    def listar_por_usuario(self, usuario_id, usuario_atual):
        if not _pode_acessar(usuario_atual, usuario_id):
            raise ForbiddenError("Não é permitido ver pedidos de outro usuário")
        return self._model().listar_por_usuario(usuario_id)

    def atualizar_status(self, pedido_id, novo_status):
        self._model().atualizar_status(pedido_id, novo_status)
        self._notifications.status_alterado(pedido_id, novo_status)
