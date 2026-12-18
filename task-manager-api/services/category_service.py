from database import db
from models.category import Category
from utils.errors import Conflict, NotFound


def _get_existing(category_id):
    category = Category.find(category_id)
    if not category:
        raise NotFound('Categoria não encontrada')
    return category


def list_categories():
    return [{**category.to_dict(), 'task_count': task_count}
            for category, task_count in Category.list_with_task_counts()]


def create_category(values):
    category = Category(**values)
    db.session.add(category)
    db.session.commit()
    return category.to_dict()


def update_category(category_id, values):
    category = _get_existing(category_id)
    for field, value in values.items():
        setattr(category, field, value)
    db.session.commit()
    return category.to_dict()


def delete_category(category_id):
    _get_existing(category_id)
    deleted = Category.delete_if_unused(category_id)
    db.session.commit()
    if not deleted:
        _get_existing(category_id)
        raise Conflict('Categoria tem tarefas e não pode ser excluída')
