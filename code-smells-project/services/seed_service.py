"""Preparação do banco no boot: migração de senhas, índice de e-mail e dados de exemplo.

É idempotente: um segundo boot não duplica registros.
"""
import logging
import secrets

from constantes import ADMIN_EMAIL, PAPEL_ADMIN, PAPEL_CLIENTE
from services import senha as senhas

logger = logging.getLogger(__name__)

PRODUTOS_EXEMPLO = (
    ("Notebook Gamer", "Notebook potente para jogos", 5999.99, 10, "informatica"),
    ("Mouse Wireless", "Mouse sem fio ergonômico", 89.90, 50, "informatica"),
    ("Teclado Mecânico", "Teclado mecânico RGB", 299.90, 30, "informatica"),
    ("Monitor 27''", "Monitor 27 polegadas 144hz", 1899.90, 15, "informatica"),
    ("Headset Gamer", "Headset com microfone", 199.90, 25, "informatica"),
    ("Cadeira Gamer", "Cadeira ergonômica", 1299.90, 8, "moveis"),
    ("Webcam HD", "Webcam 1080p", 249.90, 20, "informatica"),
    ("Hub USB", "Hub USB 3.0 7 portas", 79.90, 40, "informatica"),
    ("SSD 1TB", "SSD NVMe 1TB", 449.90, 35, "informatica"),
    ("Camiseta Dev", "Camiseta estampa código", 59.90, 100, "vestuario"),
)

CLIENTES_EXEMPLO = (
    ("João Silva", "joao@email.com"),
    ("Maria Santos", "maria@email.com"),
)


class SeedService:
    def __init__(self, db, produtos, usuarios, settings):
        self._db = db
        self._produtos = produtos
        self._usuarios = usuarios
        self._settings = settings

    def preparar(self):
        self._db.criar_schema()
        with self._db.transaction():
            self._migrar_senhas()
            self._garantir_email_unico()
            self._criar_admin()
            self._criar_exemplos()

    def _migrar_senhas(self):
        for registro in self._usuarios.listar_senhas():
            if not senhas.eh_hash(registro["senha"]):
                self._usuarios.atualizar_senha(registro["id"], senhas.gerar_hash(registro["senha"]))

    def _garantir_email_unico(self):
        duplicados = self._usuarios.contar_emails_duplicados()
        if duplicados:
            raise SystemExit(
                f"Boot interrompido: {duplicados} e-mail(s) repetido(s) na tabela usuarios. "
                "Remova os duplicados do loja.db e inicie novamente."
            )
        self._usuarios.criar_indice_email()

    def _criar_admin(self):
        if self._usuarios.email_existe(ADMIN_EMAIL):
            return
        if not self._settings.admin_password:
            logger.warning("ADMIN_PASSWORD não definida: nenhum admin foi criado")
            return
        self._usuarios.criar(
            "Admin", ADMIN_EMAIL, senhas.gerar_hash(self._settings.admin_password), PAPEL_ADMIN
        )

    def _criar_exemplos(self):
        if self._produtos.contar():
            return
        for produto in PRODUTOS_EXEMPLO:
            self._produtos.criar(*produto)
        for nome, email in CLIENTES_EXEMPLO:
            if not self._usuarios.email_existe(email):
                senha = self._settings.seed_user_password or secrets.token_urlsafe(32)
                self._usuarios.criar(nome, email, senhas.gerar_hash(senha), PAPEL_CLIENTE)
