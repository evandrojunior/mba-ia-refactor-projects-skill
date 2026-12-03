"""Thin HTTP blueprints: parse request → delegate to controller → format response.

No ORM queries, no business rules, no hashing — those live in controllers/services.
"""
from flask import Blueprint, request, jsonify
from controllers.task_controller import TaskController

task_bp = Blueprint("tasks", __name__)


@task_bp.route("/tasks", methods=["GET"])
def get_tasks():
    tasks = TaskController.list_tasks()
    return jsonify(tasks), 200


@task_bp.route("/tasks/<int:task_id>", methods=["GET"])
def get_task(task_id):
    task = TaskController.get_task(task_id)
    return jsonify(task), 200


@task_bp.route("/tasks", methods=["POST"])
def create_task():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Dados inválidos"}), 400
    task = TaskController.create_task(data)
    return jsonify(task.to_dict()), 201


@task_bp.route("/tasks/<int:task_id>", methods=["PUT"])
def update_task(task_id):
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Dados inválidos"}), 400
    task = TaskController.update_task(task_id, data)
    return jsonify(task.to_dict()), 200


@task_bp.route("/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    TaskController.delete_task(task_id)
    return jsonify({"message": "Task deletada com sucesso"}), 200


@task_bp.route("/tasks/search", methods=["GET"])
def search_tasks():
    query = request.args.get("q", "")
    status = request.args.get("status", "")
    priority = request.args.get("priority", "")
    user_id = request.args.get("user_id", "")
    results = TaskController.search_tasks(query, status, priority, user_id)
    return jsonify(results), 200


@task_bp.route("/tasks/stats", methods=["GET"])
def task_stats():
    stats = TaskController.get_stats()
    return jsonify(stats), 200
