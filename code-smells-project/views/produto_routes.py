from flask import Blueprint, request

from views import validators
from views.responses import success


def create_produto_blueprint(controller, auth):
    bp = Blueprint("produtos", __name__)

    @bp.get("/produtos")
    def listar_produtos():
        return success(controller.listar())

    @bp.get("/produtos/busca")
    def buscar_produtos():
        filtros = validators.validar_filtros_busca(request.args)
        resultados = controller.buscar_produtos(**filtros)
        return success(resultados, total=len(resultados))

    @bp.get("/produtos/<int:produto_id>")
    def buscar_produto(produto_id):
        return success(controller.buscar(produto_id))

    @bp.post("/produtos")
    @auth.require_admin
    def criar_produto():
        dados = validators.validar_produto(validators.get_json_body())
        produto_id = controller.criar(dados)
        return success({"id": produto_id}, status=201, mensagem="Produto criado")

    @bp.put("/produtos/<int:produto_id>")
    @auth.require_admin
    def atualizar_produto(produto_id):
        controller.buscar(produto_id)  # 404 antes de validar o corpo (comportamento original)
        dados = validators.validar_produto(validators.get_json_body())
        controller.atualizar(produto_id, dados)
        return success(mensagem="Produto atualizado")

    @bp.delete("/produtos/<int:produto_id>")
    @auth.require_admin
    def deletar_produto(produto_id):
        controller.deletar(produto_id)
        return success(mensagem="Produto deletado")

    return bp
