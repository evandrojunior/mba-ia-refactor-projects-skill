import logging

from errors import NotFoundError, UnauthorizedError
from models.usuario_model import UsuarioModel

logger = logging.getLogger(__name__)


class UsuarioController:
    def __init__(self, get_db, security_service):
        self._get_db = get_db
        self._security = security_service

    def _model(self):
        return UsuarioModel(self._get_db())

    def listar(self):
        return self._model().listar()

    def buscar(self, usuario_id):
        usuario = self._model().buscar_por_id(usuario_id)
        if usuario is None:
            raise NotFoundError("Usuário não encontrado")
        return usuario

    def criar(self, nome, email, senha):
        usuario_id = self._model().criar(nome, email, self._security.hash_password(senha))
        logger.info("Usuário criado: id=%s", usuario_id)
        return usuario_id

    def login(self, email, senha):
        model = self._model()
        for credencial in model.listar_credenciais_por_email(email):
            if not self._security.verify_password(credencial["senha"], senha):
                continue
            if self._security.is_legacy_password(credencial["senha"]):
                # upgrade transparente de senhas antigas em texto puro
                model.atualizar_senha(credencial["id"], self._security.hash_password(senha))
            logger.info("Login bem-sucedido: usuario_id=%s", credencial["id"])
            usuario = {
                "id": credencial["id"],
                "nome": credencial["nome"],
                "email": credencial["email"],
                "tipo": credencial["tipo"],
            }
            return usuario, self._security.issue_token(credencial["id"])
        logger.info("Login falhou")
        raise UnauthorizedError("Email ou senha inválidos")
