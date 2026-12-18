def registrar(app, controller, auth):
    rota = app.add_url_rule
    # o dono é conferido no controller, porque usuario_id vem no corpo
    rota("/pedidos", "criar_pedido", auth.autenticado(controller.criar), methods=["POST"])
    rota("/pedidos", "listar_todos_pedidos", auth.admin(controller.listar_todos), methods=["GET"])
    rota("/pedidos/usuario/<int:usuario_id>", "listar_pedidos_usuario",
         auth.dono_ou_admin(controller.listar_do_usuario), methods=["GET"])
    rota("/pedidos/<int:pedido_id>/status", "atualizar_status_pedido",
         auth.admin(controller.atualizar_status), methods=["PUT"])
