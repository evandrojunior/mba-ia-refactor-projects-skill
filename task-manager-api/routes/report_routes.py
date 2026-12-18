from flask import Blueprint

from controllers import report_controller as controller
from middlewares.auth import admin_required, self_or_admin

report_bp = Blueprint('reports', __name__)

report_bp.add_url_rule('/reports/summary', 'summary_report',
                       admin_required(controller.summary_report), methods=['GET'])
report_bp.add_url_rule('/reports/user/<int:user_id>', 'user_report',
                       self_or_admin(controller.user_report), methods=['GET'])
