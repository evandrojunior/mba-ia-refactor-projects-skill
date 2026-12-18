import secrets
import sqlite3

from constantes import ADMIN_EMAIL, PAPEL_CLIENTE
from erros import Conflito, NaoAutenticado
from models.usuario_model import CAMPOS_LOGIN, serializar
from services import senha as senhas

EMAIL_EM_USO = "Email já cadastrado"


class UsuarioService:
    def __init__(self, usuarios):
        self._usuarios = usuarios
        # usado quando o e-mail não existe, para o login levar o mesmo tempo
        self._hash_descartavel = senhas.gerar_hash(secrets.token_urlsafe(32))

    def cadastrar(self, nome, email, senha):
        """Cadastro público: sempre cliente. O e-mail do admin do seed é reservado."""
        if email.lower() == ADMIN_EMAIL:
            raise Conflito(EMAIL_EM_USO)
        try:
            return self._usuarios.criar(nome, email, senhas.gerar_hash(senha), PAPEL_CLIENTE)
        except sqlite3.IntegrityError:
            raise Conflito(EMAIL_EM_USO)

    def autenticar(self, email, senha):
        registro = self._usuarios.buscar_credenciais(email)
        senha_hash = registro["senha"] if registro else self._hash_descartavel
        if not senhas.conferir(senha_hash, senha) or not registro:
            raise NaoAutenticado("Email ou senha inválidos")
        return serializar(registro, CAMPOS_LOGIN)
