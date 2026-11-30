from flask import Blueprint

from views.responses import success


def create_relatorio_blueprint(controller, auth):
    bp = Blueprint("relatorios", __name__)

    @bp.get("/relatorios/vendas")
    @auth.require_admin
    def relatorio_vendas():
        return success(controller.vendas())

    return bp
