from flask import jsonify

from controllers import validators
from services import category_service


def list_categories():
    return jsonify(category_service.list_categories()), 200


def create_category():
    values = validators.category_values(validators.json_object(), creating=True)
    return jsonify(category_service.create_category(values)), 201


def update_category(category_id):
    values = validators.category_values(validators.json_object(allow_empty=True))
    return jsonify(category_service.update_category(category_id, values)), 200


def delete_category(category_id):
    category_service.delete_category(category_id)
    return jsonify({'message': 'Categoria deletada'}), 200
