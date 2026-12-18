from flask import Blueprint

from controllers import system_controller as controller
from middlewares.auth import public

system_bp = Blueprint('system', __name__)

system_bp.add_url_rule('/', 'index', public(controller.index), methods=['GET'])
system_bp.add_url_rule('/health', 'health', public(controller.health), methods=['GET'])
