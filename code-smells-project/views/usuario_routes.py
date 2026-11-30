from flask import Blueprint, g

from config.constants import TIPO_USUARIO_ADMIN
from errors import ForbiddenError
from views import validators
from views.responses import success


def create_usuario_blueprint(controller, auth):
    bp = Blueprint("usuarios", __name__)

    @bp.get("/usuarios")
    @auth.require_admin
    def listar_usuarios():
        return success(controller.listar())

    @bp.get("/usuarios/<int:usuario_id>")
    @auth.require_auth
    def buscar_usuario(usuario_id):
        usuario_atual = g.current_user
        if usuario_atual["tipo"] != TIPO_USUARIO_ADMIN and usuario_atual["id"] != usuario_id:
            raise ForbiddenError("Não é permitido ver outro usuário")
        return success(controller.buscar(usuario_id))

    @bp.post("/usuarios")
    def criar_usuario():
        nome, email, senha = validators.validar_usuario(validators.get_json_body())
        usuario_id = controller.criar(nome, email, senha)
        return success({"id": usuario_id}, status=201)

    @bp.post("/login")
    def login():
        email, senha = validators.validar_login(validators.get_json_body())
        usuario, token = controller.login(email, senha)
        return success(usuario, mensagem="Login OK", token=token)

    return bp
