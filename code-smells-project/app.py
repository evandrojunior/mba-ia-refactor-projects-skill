"""Composition root: configura a aplicação, injeta dependências e registra rotas/middlewares."""
import logging

from flask import Flask
from flask_cors import CORS

from config.constants import TOKEN_TTL_SECONDS
from config.settings import Settings
from controllers.pedido_controller import PedidoController
from controllers.produto_controller import ProdutoController
from controllers.relatorio_controller import RelatorioController
from controllers.sistema_controller import SistemaController
from controllers.usuario_controller import UsuarioController
from database.db import close_db, get_db, init_db
from middlewares.auth import AuthMiddleware
from middlewares.error_handler import register_error_handlers
from models.usuario_model import UsuarioModel
from services.notification_service import NotificationService
from services.security_service import SecurityService
from views.pedido_routes import create_pedido_blueprint
from views.produto_routes import create_produto_blueprint
from views.relatorio_routes import create_relatorio_blueprint
from views.sistema_routes import create_sistema_blueprint
from views.usuario_routes import create_usuario_blueprint


def create_app(settings=None):
    settings = settings or Settings()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

    app = Flask(__name__)
    app.config["SECRET_KEY"] = settings.SECRET_KEY
    app.config["DEBUG"] = settings.DEBUG
    app.config["DB_PATH"] = settings.DB_PATH
    CORS(app)

    security = SecurityService(settings.SECRET_KEY, TOKEN_TTL_SECONDS)
    init_db(settings.DB_PATH, security.hash_password)
    app.teardown_appcontext(close_db)

    auth = AuthMiddleware(security, lambda usuario_id: UsuarioModel(get_db()).buscar_por_id(usuario_id))

    app.register_blueprint(create_sistema_blueprint(SistemaController(get_db), auth))
    app.register_blueprint(create_produto_blueprint(ProdutoController(get_db), auth))
    app.register_blueprint(create_usuario_blueprint(UsuarioController(get_db, security), auth))
    app.register_blueprint(create_pedido_blueprint(PedidoController(get_db, NotificationService()), auth))
    app.register_blueprint(create_relatorio_blueprint(RelatorioController(get_db), auth))

    register_error_handlers(app)
    return app


if __name__ == "__main__":
    settings = Settings()
    application = create_app(settings)
    logging.getLogger(__name__).info("Servidor em http://%s:%s", settings.HOST, settings.PORT)
    application.run(host=settings.HOST, port=settings.PORT, debug=settings.DEBUG)
