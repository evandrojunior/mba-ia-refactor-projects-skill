"""Regras de tarefas. O dono de uma tarefa é o usuário em `user_id`."""
import logging

from config.constants import STATUS_DONE, TASK_STATUSES
from database import db
from models.category import Category
from models.task import Task
from models.user import User
from utils.clock import utc_now
from utils.errors import Forbidden, NotFound

logger = logging.getLogger(__name__)


def _scope(actor):
    """Restrição de dono para consultas: admin vê tudo."""
    return None if actor.is_admin() else actor.id


def _owned_task(actor, task_id):
    task = Task.find(task_id)
    if not task:
        raise NotFound('Task não encontrada')
    if not actor.is_admin() and task.user_id != actor.id:
        raise Forbidden('Acesso negado')
    return task


def _check_references(values):
    if values.get('user_id') is not None and not User.find(values['user_id']):
        raise NotFound('Usuário não encontrado')
    if values.get('category_id') is not None and not Category.find(values['category_id']):
        raise NotFound('Categoria não encontrada')


def with_overdue(task):
    return {**task.to_dict(), 'overdue': task.is_overdue()}


def list_tasks(actor):
    return [
        {**with_overdue(task),
         'user_name': task.user.name if task.user else None,
         'category_name': task.category.name if task.category else None}
        for task in Task.list_all(owner_id=_scope(actor), with_relations=True)
    ]


def get_task(actor, task_id):
    return with_overdue(_owned_task(actor, task_id))


def search_tasks(actor, filters):
    return [task.to_dict() for task in Task.search(owner_id=_scope(actor), **filters)]


def create_task(actor, values):
    if not actor.is_admin():
        if values.get('user_id') not in (None, actor.id):
            raise Forbidden('Só é permitido criar tarefas para si')
        values['user_id'] = actor.id
    _check_references(values)

    task = Task(**values)
    db.session.add(task)
    db.session.commit()
    logger.info('Task criada: %s', task.id)
    return task.to_dict()


def update_task(actor, task_id, values):
    task = _owned_task(actor, task_id)
    if not actor.is_admin() and 'user_id' in values and values['user_id'] != actor.id:
        raise Forbidden('Só um admin pode reatribuir tarefas')
    _check_references(values)

    for field, value in values.items():
        setattr(task, field, value)
    task.updated_at = utc_now()
    db.session.commit()
    logger.info('Task atualizada: %s', task.id)
    return task.to_dict()


def delete_task(actor, task_id):
    _owned_task(actor, task_id)
    if not Task.delete_by_id(task_id):
        raise NotFound('Task não encontrada')
    db.session.commit()
    logger.info('Task deletada: %s', task_id)


def completion_rate(done, total):
    return round((done / total) * 100, 2) if total > 0 else 0


def summarize(tasks):
    """Contagens por status e atraso de uma lista de tarefas."""
    summary = {status: 0 for status in TASK_STATUSES}
    for task in tasks:
        if task.status in summary:
            summary[task.status] += 1
    summary['total'] = len(tasks)
    summary['overdue'] = sum(task.is_overdue() for task in tasks)
    summary['completion_rate'] = completion_rate(summary[STATUS_DONE], summary['total'])
    return summary


def task_stats(actor):
    return summarize(Task.list_all(owner_id=_scope(actor)))
