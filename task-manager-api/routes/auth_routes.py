from flask import Blueprint

from controllers import auth_controller as controller
from middlewares.auth import public

auth_bp = Blueprint('auth', __name__)

auth_bp.add_url_rule('/login', 'login', public(controller.login), methods=['POST'])
