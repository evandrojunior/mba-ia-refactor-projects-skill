from routes.auth_routes import auth_bp
from routes.category_routes import category_bp
from routes.report_routes import report_bp
from routes.system_routes import system_bp
from routes.task_routes import task_bp
from routes.user_routes import user_bp

BLUEPRINTS = (system_bp, auth_bp, task_bp, user_bp, category_bp, report_bp)
