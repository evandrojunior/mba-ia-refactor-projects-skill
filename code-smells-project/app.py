"""Composição e inicialização da aplicação."""
import logging

from flask import Flask
from flask_cors import CORS

from config.settings import carregar_settings
from controllers.pedido_controller import PedidoController
from controllers.produto_controller import ProdutoController
from controllers.relatorio_controller import RelatorioController
from controllers.sistema_controller import SistemaController
from controllers.usuario_controller import UsuarioController
from database import Database
from middlewares.auth import Auth, Tokens
from middlewares.erros import registrar_erros
from models.pedido_model import PedidoModel
from models.produto_model import ProdutoModel
from models.usuario_model import UsuarioModel
from routes import pedido_routes, produto_routes, sistema_routes, usuario_routes
from services.admin_service import AdminService
from services.notificacao_service import NotificacaoService
from services.pedido_service import PedidoService
from services.produto_service import ProdutoService
from services.relatorio_service import RelatorioService
from services.seed_service import SeedService
from services.usuario_service import UsuarioService

logger = logging.getLogger(__name__)


def create_app(settings):
    app = Flask(__name__)
    app.config["DEBUG"] = settings.debug
    CORS(app)

    db = Database(settings.db_path)
    db.init_app(app)
    produtos, usuarios, pedidos = ProdutoModel(db), UsuarioModel(db), PedidoModel(db)

    tokens = Tokens(settings.secret_key, settings.token_ttl)
    auth = Auth(tokens, usuarios)

    produto_service = ProdutoService(db, produtos)
    pedido_service = PedidoService(db, pedidos, produtos, usuarios, NotificacaoService())
    admin_service = AdminService(db, pedidos, produtos, usuarios)

    produto_routes.registrar(app, ProdutoController(produto_service, produtos), auth)
    usuario_routes.registrar(app, UsuarioController(UsuarioService(usuarios), usuarios, tokens), auth)
    pedido_routes.registrar(app, PedidoController(pedido_service, pedidos), auth)
    sistema_routes.registrar(
        app,
        SistemaController(db, admin_service),
        RelatorioController(RelatorioService(pedidos)),
        auth,
    )
    registrar_erros(app)

    with app.app_context():
        SeedService(db, produtos, usuarios, settings).preparar()
    return app


logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
settings = carregar_settings()
app = create_app(settings)

if __name__ == "__main__":
    logger.info("Servidor iniciado em http://%s:%s", settings.host, settings.port)
    app.run(host=settings.host, port=settings.port, debug=settings.debug)
