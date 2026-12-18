from flask import Blueprint

from controllers import category_controller as controller
from middlewares.auth import admin_required, public

category_bp = Blueprint('categories', __name__)


def _route(rule, view, method, guard):
    category_bp.add_url_rule(rule, view.__name__, guard(view), methods=[method])


_route('/categories', controller.list_categories, 'GET', public)
_route('/categories', controller.create_category, 'POST', admin_required)
_route('/categories/<int:category_id>', controller.update_category, 'PUT', admin_required)
_route('/categories/<int:category_id>', controller.delete_category, 'DELETE', admin_required)
