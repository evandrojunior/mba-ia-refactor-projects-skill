def registrar(app, controller, auth):
    rota = app.add_url_rule
    rota("/usuarios", "listar_usuarios", auth.admin(controller.listar), methods=["GET"])
    rota("/usuarios/<int:usuario_id>", "buscar_usuario", auth.dono_ou_admin(controller.obter), methods=["GET"])
    rota("/usuarios", "criar_usuario", controller.criar, methods=["POST"])  # cadastro público
    rota("/login", "login", controller.login, methods=["POST"])  # público
