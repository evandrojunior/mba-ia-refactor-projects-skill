from sqlalchemy import delete, func, or_, select
from sqlalchemy.orm import joinedload

from config.constants import (CLOSED_STATUSES, DEFAULT_PRIORITY, STATUS_DONE, STATUS_PENDING,
                              TAGS_MAX_LENGTH, TITLE_MAX_LENGTH)
from database import db
from utils.clock import utc_now


class Task(db.Model):
    __tablename__ = 'tasks'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(TITLE_MAX_LENGTH), nullable=False)
    description = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(50), default=STATUS_PENDING)
    priority = db.Column(db.Integer, default=DEFAULT_PRIORITY)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=utc_now)
    updated_at = db.Column(db.DateTime, default=utc_now, onupdate=utc_now)
    due_date = db.Column(db.DateTime, nullable=True)
    tags = db.Column(db.String(TAGS_MAX_LENGTH), nullable=True)

    user = db.relationship('User')
    category = db.relationship('Category')

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'status': self.status,
            'priority': self.priority,
            'user_id': self.user_id,
            'category_id': self.category_id,
            'created_at': str(self.created_at),
            'updated_at': str(self.updated_at),
            'due_date': str(self.due_date) if self.due_date else None,
            'tags': self.tags.split(',') if self.tags else [],
        }

    def is_overdue(self):
        return bool(self.due_date
                    and self.due_date < utc_now()
                    and self.status not in CLOSED_STATUSES)

    @classmethod
    def find(cls, task_id):
        return db.session.get(cls, task_id)

    @classmethod
    def list_all(cls, owner_id=None, with_relations=False):
        """owner_id=None significa sem restrição de dono."""
        statement = select(cls).order_by(cls.id)
        if owner_id is not None:
            statement = statement.where(cls.user_id == owner_id)
        if with_relations:
            statement = statement.options(joinedload(cls.user), joinedload(cls.category))
        return db.session.scalars(statement).all()

    @classmethod
    def search(cls, owner_id=None, text=None, status=None, priority=None, user_id=None):
        statement = select(cls).order_by(cls.id)
        if owner_id is not None:
            statement = statement.where(cls.user_id == owner_id)
        if text:
            pattern = f'%{text}%'
            statement = statement.where(or_(cls.title.like(pattern), cls.description.like(pattern)))
        if status:
            statement = statement.where(cls.status == status)
        if priority is not None:
            statement = statement.where(cls.priority == priority)
        if user_id is not None:
            statement = statement.where(cls.user_id == user_id)
        return db.session.scalars(statement).all()

    @classmethod
    def count(cls, *conditions):
        return db.session.scalar(select(func.count(cls.id)).where(*conditions))

    @classmethod
    def count_created_since(cls, moment):
        return cls.count(cls.created_at >= moment)

    @classmethod
    def count_done_since(cls, moment):
        return cls.count(cls.status == STATUS_DONE, cls.updated_at >= moment)

    @classmethod
    def delete_by_id(cls, task_id):
        return db.session.execute(delete(cls).where(cls.id == task_id)).rowcount
