from flask import Blueprint

from controllers import task_controller as controller
from middlewares.auth import login_required

task_bp = Blueprint('tasks', __name__)


def _route(rule, view, method):
    task_bp.add_url_rule(rule, view.__name__, login_required(view), methods=[method])


# O dono de cada tarefa é conferido em services/task_service.py.
_route('/tasks', controller.list_tasks, 'GET')
_route('/tasks', controller.create_task, 'POST')
_route('/tasks/search', controller.search_tasks, 'GET')
_route('/tasks/stats', controller.task_stats, 'GET')
_route('/tasks/<int:task_id>', controller.get_task, 'GET')
_route('/tasks/<int:task_id>', controller.update_task, 'PUT')
_route('/tasks/<int:task_id>', controller.delete_task, 'DELETE')
