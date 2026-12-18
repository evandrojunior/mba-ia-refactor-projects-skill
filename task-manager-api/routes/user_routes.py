from flask import Blueprint

from controllers import user_controller as controller
from middlewares.auth import admin_required, optional_auth, self_or_admin

user_bp = Blueprint('users', __name__)


def _route(rule, view, method, guard):
    user_bp.add_url_rule(rule, view.__name__, guard(view), methods=[method])


_route('/users', controller.list_users, 'GET', admin_required)
_route('/users', controller.create_user, 'POST', optional_auth)
_route('/users/<int:user_id>', controller.get_user, 'GET', self_or_admin)
_route('/users/<int:user_id>', controller.update_user, 'PUT', self_or_admin)
_route('/users/<int:user_id>', controller.delete_user, 'DELETE', admin_required)
_route('/users/<int:user_id>/tasks', controller.get_user_tasks, 'GET', self_or_admin)
