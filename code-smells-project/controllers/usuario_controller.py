import logging

from flask import jsonify

from controllers import validadores
from erros import NaoAutenticado, NaoEncontrado

logger = logging.getLogger(__name__)


class UsuarioController:
    def __init__(self, service, usuarios, tokens):
        self._service = service
        self._usuarios = usuarios
        self._tokens = tokens

    def listar(self):
        return jsonify({"dados": self._usuarios.listar(), "sucesso": True}), 200

    def obter(self, usuario_id):
        usuario = self._usuarios.buscar_por_id(usuario_id)
        if not usuario:
            raise NaoEncontrado("Usuário não encontrado")
        return jsonify({"dados": usuario, "sucesso": True}), 200

    def criar(self):
        usuario_id = self._service.cadastrar(*validadores.cadastro(validadores.corpo_objeto()))
        logger.info("Usuário %s criado", usuario_id)
        return jsonify({"dados": {"id": usuario_id}, "sucesso": True}), 201

    def login(self):
        email, senha = validadores.credenciais(validadores.corpo_objeto(aceitar_vazio=True))
        try:
            usuario = self._service.autenticar(email, senha)
        except NaoAutenticado:
            logger.info("Login falhou")
            raise
        logger.info("Login bem-sucedido do usuário %s", usuario["id"])
        return jsonify({
            "dados": usuario,
            "token": self._tokens.emitir(usuario["id"]),
            "sucesso": True,
            "mensagem": "Login OK",
        }), 200
