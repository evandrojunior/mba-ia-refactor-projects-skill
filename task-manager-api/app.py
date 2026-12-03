"""Application composition root.

Wires configuration, database, error handling, and HTTP blueprints into a
single Flask application via the `create_app()` factory (recommended for
testability). All secrets/config come from `config.settings` (environment
driven) — nothing is hardcoded here.
"""
from flask import Flask, jsonify
from flask_cors import CORS

from config.settings import settings
from database import db, init_db
from middlewares.error_handler import register_error_handlers
import models  # noqa: F401  (registers all ORM models before create_all)
from routes.task_routes import task_bp
from routes.user_routes import user_bp
from routes.report_routes import report_bp


def create_app() -> Flask:
    """Build and configure the Flask application."""
    app = Flask(__name__)

    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{settings.DB_PATH}"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["SECRET_KEY"] = settings.SECRET_KEY
    app.config["DEBUG"] = settings.DEBUG

    CORS(app)

    # Bind the SQLAlchemy instance (and enable SQLite foreign keys).
    init_db(app)

    # Centralized error handling before any route can raise.
    register_error_handlers(app)

    app.register_blueprint(task_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(report_bp)

    @app.route("/")
    def index():
        return jsonify({"message": "Task Manager API", "version": "1.0"})

    @app.route("/health")
    def health():
        # Public liveness probe. Never leaks secrets or internal config.
        from utils.time import utc_now
        return jsonify({"status": "ok", "timestamp": str(utc_now())})

    # Create the schema on boot (models are imported above so they are
    # registered on the metadata before create_all runs).
    with app.app_context():
        db.create_all()

    return app


# Module-level app for `flask run` and for scripts that do `from app import app`.
app = create_app()


if __name__ == "__main__":
    app.run(host=settings.HOST, port=settings.PORT, debug=settings.DEBUG)
