from flask import g, jsonify

from controllers import validators
from services import user_service


def list_users():
    return jsonify(user_service.list_users()), 200


def get_user(user_id):
    return jsonify(user_service.get_user(user_id)), 200


def get_user_tasks(user_id):
    return jsonify(user_service.get_user_tasks(user_id)), 200


def create_user():
    values = validators.user_values(validators.json_object(), creating=True)
    return jsonify(user_service.create_user(g.current_user, values)), 201


def update_user(user_id):
    values = validators.user_values(validators.json_object())
    return jsonify(user_service.update_user(g.current_user, user_id, values)), 200


def delete_user(user_id):
    user_service.delete_user(user_id)
    return jsonify({'message': 'Usuário deletado com sucesso'}), 200
