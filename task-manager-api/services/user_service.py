import logging

from sqlalchemy.exc import IntegrityError

from config.constants import ROLE_ADMIN, ROLE_USER
from database import db
from models.task import Task
from models.user import User
from services.task_service import with_overdue
from utils.errors import Conflict, Forbidden, NotFound

logger = logging.getLogger(__name__)

EMAIL_TAKEN = 'Email já cadastrado'
LAST_ADMIN = 'Não é permitido remover o último admin ativo'
USER_TASK_FIELDS = ('id', 'title', 'description', 'status', 'priority',
                    'created_at', 'due_date', 'overdue')


def get_existing(user_id):
    user = User.find(user_id)
    if not user:
        raise NotFound('Usuário não encontrado')
    return user


def list_users():
    return [{**user.to_dict(), 'task_count': total}
            for user, total, _done in User.list_with_task_totals()]


def get_user(user_id):
    user = get_existing(user_id)
    return {**user.to_dict(),
            'tasks': [task.to_dict() for task in Task.list_all(owner_id=user_id)]}


def get_user_tasks(user_id):
    get_existing(user_id)
    result = []
    for task in Task.list_all(owner_id=user_id):
        data = with_overdue(task)
        result.append({field: data[field] for field in USER_TASK_FIELDS})
    return result


def create_user(actor, values):
    """actor é None no cadastro anônimo."""
    if values['role'] != ROLE_USER and not (actor and actor.is_admin()):
        raise Forbidden('Só um admin pode atribuir este papel')

    user = User(name=values['name'], email=values['email'], role=values['role'])
    user.set_password(values['password'])
    db.session.add(user)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        raise Conflict(EMAIL_TAKEN) from None
    logger.info('Usuário criado: %s', user.id)
    return user.to_dict()


def update_user(actor, user_id, values):
    if not actor.is_admin() and ('role' in values or 'active' in values):
        raise Forbidden('Só um admin pode alterar papel ou situação')
    get_existing(user_id)

    values = dict(values)
    if 'password' in values:
        values['password'] = User.hash_password(values['password'])
    removes_admin = (values.get('role', ROLE_ADMIN) != ROLE_ADMIN
                     or values.get('active') is False)

    if values:
        try:
            changed = User.update_fields(user_id, values, removes_admin)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise Conflict(EMAIL_TAKEN) from None
        if not changed:
            get_existing(user_id)
            raise Conflict(LAST_ADMIN)
    return get_existing(user_id).to_dict()


def delete_user(user_id):
    get_existing(user_id)
    deleted = User.delete_if_allowed(user_id)
    db.session.commit()
    if not deleted:
        get_existing(user_id)
        if Task.count(Task.user_id == user_id):
            raise Conflict('Usuário tem tarefas; desative com active=false em vez de excluir')
        raise Conflict(LAST_ADMIN)
    logger.info('Usuário deletado: %s', user_id)
