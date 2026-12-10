"""Thin HTTP blueprints for user and auth endpoints."""
from flask import Blueprint, g, request, jsonify
from controllers.user_controller import UserController
from middlewares.auth_middleware import requires_admin

user_bp = Blueprint("users", __name__)


@user_bp.route("/users", methods=["GET"])
def get_users():
    users = UserController.list_users()
    return jsonify(users), 200


@user_bp.route("/users/<int:user_id>", methods=["GET"])
def get_user(user_id):
    user = UserController.get_user(user_id)
    return jsonify(user), 200


@user_bp.route("/users", methods=["POST"])
@requires_admin
def create_user():
    data = request.get_json(silent=True)
    if not data or not isinstance(data, dict):
        return jsonify({"error": "Dados inválidos"}), 400
    user = UserController.create_user(data, actor=g.current_user)
    return jsonify(user.to_dict()), 201


@user_bp.route("/users/<int:user_id>", methods=["PUT"])
@requires_admin
def update_user(user_id):
    data = request.get_json(silent=True)
    if not data or not isinstance(data, dict):
        return jsonify({"error": "Dados inválidos"}), 400
    user = UserController.update_user(user_id, data, actor=g.current_user)
    return jsonify(user.to_dict()), 200


@user_bp.route("/users/<int:user_id>", methods=["DELETE"])
@requires_admin
def delete_user(user_id):
    UserController.delete_user(user_id)
    return jsonify({"message": "Usuário deletado com sucesso"}), 200


@user_bp.route("/users/<int:user_id>/tasks", methods=["GET"])
def get_user_tasks(user_id):
    tasks = UserController.get_user_tasks(user_id)
    return jsonify(tasks), 200


@user_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Dados inválidos"}), 400
    result = UserController.login(data.get("email"), data.get("password"))
    return jsonify(result), 200
