def registrar(app, controller, auth):
    rota = app.add_url_rule
    rota("/produtos", "listar_produtos", controller.listar, methods=["GET"])
    rota("/produtos/busca", "buscar_produtos", controller.buscar_por_termo, methods=["GET"])
    rota("/produtos/<int:produto_id>", "buscar_produto", controller.obter, methods=["GET"])
    rota("/produtos", "criar_produto", auth.admin(controller.criar), methods=["POST"])
    rota("/produtos/<int:produto_id>", "atualizar_produto", auth.admin(controller.atualizar), methods=["PUT"])
    rota("/produtos/<int:produto_id>", "deletar_produto", auth.admin(controller.excluir), methods=["DELETE"])
