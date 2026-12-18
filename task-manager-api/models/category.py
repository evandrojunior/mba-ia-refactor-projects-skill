from sqlalchemy import delete, func, select

from config.constants import (CATEGORY_DESCRIPTION_MAX_LENGTH, CATEGORY_NAME_MAX_LENGTH,
                              DEFAULT_COLOR)
from database import db
from models.task import Task
from utils.clock import utc_now


class Category(db.Model):
    __tablename__ = 'categories'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(CATEGORY_NAME_MAX_LENGTH), nullable=False)
    description = db.Column(db.String(CATEGORY_DESCRIPTION_MAX_LENGTH), nullable=True)
    color = db.Column(db.String(7), default=DEFAULT_COLOR)
    created_at = db.Column(db.DateTime, default=utc_now)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'color': self.color,
            'created_at': str(self.created_at),
        }

    @classmethod
    def find(cls, category_id):
        return db.session.get(cls, category_id)

    @classmethod
    def count(cls):
        return db.session.scalar(select(func.count(cls.id)))

    @classmethod
    def list_with_task_counts(cls):
        statement = (select(cls, func.count(Task.id))
                     .outerjoin(Task, Task.category_id == cls.id)
                     .group_by(cls.id)
                     .order_by(cls.id))
        return db.session.execute(statement).all()

    @classmethod
    def delete_if_unused(cls, category_id):
        has_tasks = select(Task.id).where(Task.category_id == category_id).exists()
        statement = delete(cls).where(cls.id == category_id, ~has_tasks)
        return db.session.execute(
            statement, execution_options={'synchronize_session': False}).rowcount
