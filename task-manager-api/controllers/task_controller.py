from flask import g, jsonify, request

from controllers import validators
from services import task_service


def list_tasks():
    return jsonify(task_service.list_tasks(g.current_user)), 200


def get_task(task_id):
    return jsonify(task_service.get_task(g.current_user, task_id)), 200


def create_task():
    values = validators.task_values(validators.json_object(), creating=True)
    return jsonify(task_service.create_task(g.current_user, values)), 201


def update_task(task_id):
    values = validators.task_values(validators.json_object())
    return jsonify(task_service.update_task(g.current_user, task_id, values)), 200


def delete_task(task_id):
    task_service.delete_task(g.current_user, task_id)
    return jsonify({'message': 'Task deletada com sucesso'}), 200


def search_tasks():
    filters = validators.search_filters(request.args)
    return jsonify(task_service.search_tasks(g.current_user, filters)), 200


def task_stats():
    return jsonify(task_service.task_stats(g.current_user)), 200
