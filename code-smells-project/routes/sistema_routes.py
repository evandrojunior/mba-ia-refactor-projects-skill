def registrar(app, sistema, relatorios, auth):
    rota = app.add_url_rule
    rota("/", "index", sistema.index, methods=["GET"])
    rota("/health", "health_check", sistema.health, methods=["GET"])
    rota("/relatorios/vendas", "relatorio_vendas", auth.admin(relatorios.vendas), methods=["GET"])
    rota("/admin/reset-db", "reset_database", auth.admin(sistema.resetar_banco), methods=["POST"])
    rota("/admin/query", "executar_query", sistema.query_removida, methods=["POST"])  # 410
