from flask import current_app, jsonify

from controllers import validators
from services import auth_service


def login():
    email, password = validators.credentials(validators.json_object())
    user, token = auth_service.login(email, password, current_app.config['SECRET_KEY'])
    return jsonify({'message': 'Login realizado com sucesso',
                    'user': user.to_dict(), 'token': token}), 200
