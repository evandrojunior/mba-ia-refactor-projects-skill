"""Composição: cria a aplicação, liga o banco e registra rotas e tratamento de erros."""
import logging

from flask import Flask
from flask_cors import CORS

import models  # noqa: F401  (registra as tabelas)
from config.settings import load_settings
from database import db
from middlewares.errors import register_error_handlers
from routes import BLUEPRINTS


def create_app(overrides=None):
    app = Flask(__name__)
    app.config.from_mapping(load_settings())
    app.config.update(overrides or {})

    CORS(app)
    db.init_app(app)
    register_error_handlers(app)
    for blueprint in BLUEPRINTS:
        app.register_blueprint(blueprint)

    with app.app_context():
        db.create_all()
    return app


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(name)s: %(message)s')
    application = create_app()
    application.run(debug=application.config['DEBUG'],
                    host=application.config['HOST'],
                    port=application.config['PORT'])
