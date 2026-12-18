"""Uma validação por entidade, usada na criação e na edição."""
import re
from datetime import datetime

from flask import request

from config import constants
from utils.errors import NotFound, ValidationError

EMAIL_PATTERN = re.compile(r'[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+')
COLOR_PATTERN = re.compile(r'#[0-9a-fA-F]{6}')


def json_object(allow_empty=False):
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or (not data and not allow_empty):
        raise ValidationError('Dados inválidos')
    return data


def _text(value, message):
    if not isinstance(value, str):
        raise ValidationError(message)
    try:
        value.encode('utf-8')
    except UnicodeEncodeError:
        raise ValidationError(message) from None
    return value


def _required(data, field, message):
    if data.get(field) in (None, ''):
        raise ValidationError(message)


def _title(value):
    value = _text(value, 'Título inválido')
    if len(value.strip()) < constants.TITLE_MIN_LENGTH:
        raise ValidationError('Título muito curto')
    if len(value) > constants.TITLE_MAX_LENGTH:
        raise ValidationError('Título muito longo')
    return value


def _description(value):
    return None if value is None else _text(value, 'Descrição inválida')


def _status(value):
    if value not in constants.TASK_STATUSES:
        raise ValidationError('Status inválido')
    return value


def _priority(value):
    if type(value) is not int or not constants.MIN_PRIORITY <= value <= constants.MAX_PRIORITY:
        raise ValidationError(
            f'Prioridade deve ser entre {constants.MIN_PRIORITY} e {constants.MAX_PRIORITY}')
    return value


def _reference(name, missing):
    def validate(value):
        if value is None:
            return None
        if type(value) is not int:
            raise ValidationError(f'{name} deve ser um número inteiro')
        if not 0 < value <= constants.MAX_DB_INTEGER:
            raise NotFound(missing)
        return value
    return validate


def _due_date(value):
    if value in (None, ''):
        return None
    try:
        return datetime.strptime(_text(value, 'Formato de data inválido'), constants.DATE_FORMAT)
    except ValueError:
        raise ValidationError('Formato de data inválido. Use YYYY-MM-DD') from None


def _tags(value):
    if value is None:
        return None
    if isinstance(value, list):
        value = ','.join(_text(tag, 'Tags inválidas') for tag in value)
    value = _text(value, 'Tags inválidas')
    if len(value) > constants.TAGS_MAX_LENGTH:
        raise ValidationError('Tags muito longas')
    return value or None


TASK_FIELDS = {
    'title': _title,
    'description': _description,
    'status': _status,
    'priority': _priority,
    'user_id': _reference('user_id', 'Usuário não encontrado'),
    'category_id': _reference('category_id', 'Categoria não encontrada'),
    'due_date': _due_date,
    'tags': _tags,
}


def _bounded_name(maximum):
    def validate(value):
        value = _text(value, 'Nome inválido')
        if not value.strip() or len(value) > maximum:
            raise ValidationError('Nome inválido')
        return value
    return validate


def _email(value):
    value = _text(value, 'Email inválido')
    if len(value) > constants.EMAIL_MAX_LENGTH or not EMAIL_PATTERN.fullmatch(value):
        raise ValidationError('Email inválido')
    return value


def _password(value):
    value = _text(value, 'Senha inválida')
    if len(value) < constants.PASSWORD_MIN_LENGTH:
        raise ValidationError(f'Senha deve ter no mínimo {constants.PASSWORD_MIN_LENGTH} caracteres')
    return value


def _role(value):
    if value not in constants.USER_ROLES:
        raise ValidationError('Role inválido')
    return value


def _active(value):
    if type(value) is not bool:
        raise ValidationError('active deve ser true ou false')
    return value


USER_FIELDS = {
    'name': _bounded_name(constants.USER_NAME_MAX_LENGTH),
    'email': _email,
    'password': _password,
    'role': _role,
    'active': _active,
}


def _category_description(value):
    value = _description(value)
    if value is not None and len(value) > constants.CATEGORY_DESCRIPTION_MAX_LENGTH:
        raise ValidationError('Descrição muito longa')
    return value


def _color(value):
    if not isinstance(value, str) or not COLOR_PATTERN.fullmatch(value):
        raise ValidationError('Cor inválida. Use #RRGGBB')
    return value


CATEGORY_FIELDS = {
    'name': _bounded_name(constants.CATEGORY_NAME_MAX_LENGTH),
    'description': _category_description,
    'color': _color,
}


def _apply(rules, data):
    return {field: rule(data[field]) for field, rule in rules.items() if field in data}


def task_values(data, creating=False):
    if creating:
        _required(data, 'title', 'Título é obrigatório')
        data = {'description': '', 'status': constants.STATUS_PENDING,
                'priority': constants.DEFAULT_PRIORITY, **data}
    return _apply(TASK_FIELDS, data)


def user_values(data, creating=False):
    if creating:
        _required(data, 'name', 'Nome é obrigatório')
        _required(data, 'email', 'Email é obrigatório')
        _required(data, 'password', 'Senha é obrigatória')
        data = {'role': constants.ROLE_USER, **{field: value for field, value in data.items() if field != 'active'}}
    return _apply(USER_FIELDS, data)


def category_values(data, creating=False):
    if creating:
        _required(data, 'name', 'Nome é obrigatório')
        data = {'description': '', 'color': constants.DEFAULT_COLOR, **data}
    return _apply(CATEGORY_FIELDS, data)


def credentials(data):
    if not data.get('email') or not data.get('password'):
        raise ValidationError('Email e senha são obrigatórios')
    return (_text(data['email'], 'Email inválido'),
            _text(data['password'], 'Senha inválida'))


def _query_integer(args, name, maximum):
    raw = args.get(name, '')
    if not raw:
        return None
    if not (raw.isascii() and raw.isdigit()) or len(raw) > len(str(constants.MAX_DB_INTEGER)) or int(raw) > maximum:
        raise ValidationError(f'Parâmetro {name} inválido')
    return int(raw)


def search_filters(args):
    return {
        'text': args.get('q') or None,
        'status': args.get('status') or None,
        'priority': _query_integer(args, 'priority', constants.MAX_PRIORITY),
        'user_id': _query_integer(args, 'user_id', constants.MAX_DB_INTEGER),
    }
