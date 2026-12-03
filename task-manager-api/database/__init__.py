"""Database layer: SQLAlchemy instance and schema/initialization helpers.

The `db` object is a plain SQLAlchemy instance (no Flask app bound yet).
`init_db` binds it to a Flask app and enables foreign-key enforcement for
SQLite, which requires registering a `connect` event listener while an
application context is active (so `db.engine` resolves).
"""
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import event

db = SQLAlchemy()


def init_db(app, *, enable_sqlite_fk: bool = True):
    """Bind the SQLAlchemy instance to a Flask app.

    Configures the per-request SQLite connection and (optionally) enables
    `PRAGMA foreign_keys=ON` so the `ondelete` cascade rules on the models
    are honored at the database level.
    """
    app.config.setdefault(
        "SQLALCHEMY_ENGINE_OPTIONS",
        {"connect_args": {"check_same_thread": False}},
    )
    db.init_app(app)

    if enable_sqlite_fk:
        with app.app_context():

            @event.listens_for(db.engine, "connect")
            def _set_sqlite_pragma(dbapi_connection, connection_record):
                cursor = dbapi_connection.cursor()
                cursor.execute("PRAGMA foreign_keys=ON")
                cursor.close()
