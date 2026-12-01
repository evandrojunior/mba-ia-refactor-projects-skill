"""Composition root da API da Loja (Flask).

Responsabilidades (e SOMENTE elas):
  * criar a aplicação via `create_app()` (fábrica, testável);
  * carregar a configuração a partir de `config.settings` (segredos via env);
  * habilitar CORS (configurável, sem wildcard em produção),
    registro do handler de erro centralizado e do teardown de conexão;
  * registrar os blueprints (camada View/Routes);
  * inicializar o schema + seed (idempotente).

Nada de SQL, hashing ou regra de negócio vive aqui.
"""
from __future__ import annotations

import logging

from flask import Flask
from flask_cors import CORS

from config.settings import settings
from database import close_db, get_db, init_db  # noqa: F401 (get_db exposto para testes)
from middlewares import error_handler
from views.admin_routes import bp as admin_bp
from views.home_routes import bp as home_bp
from views.pedido_routes import bp as pedido_bp
from views.produto_routes import bp as produto_bp
from views.relatorio_routes import bp as relatorio_bp
from views.usuario_routes import bp as usuario_bp

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = settings.SECRET_KEY
    app.config["DEBUG"] = settings.DEBUG

    # CORS configurável: padrão "*" (compatível com o legado), mas restrita via
    # variável CORS_ORIGINS quando definida — evita wildcard em produção.
    CORS(app, origins=settings.CORS_ORIGINS)

    error_handler.register(app)
    app.teardown_appcontext(close_db)

    for blueprint in (
        home_bp,
        produto_bp,
        usuario_bp,
        pedido_bp,
        relatorio_bp,
        admin_bp,
    ):
        app.register_blueprint(blueprint)

    init_db()
    return app


app = create_app()


if __name__ == "__main__":
    app.run(host=settings.HOST, port=settings.PORT, debug=settings.DEBUG)
