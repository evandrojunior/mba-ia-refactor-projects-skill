from sqlalchemy import case, delete, func, or_, select, update
from sqlalchemy.orm import aliased
from werkzeug.security import check_password_hash, generate_password_hash

from config.constants import (EMAIL_MAX_LENGTH, ROLE_ADMIN, ROLE_USER, STATUS_DONE,
                              USER_NAME_MAX_LENGTH)
from database import db
from models.task import Task
from utils.clock import utc_now

PASSWORD_HASH_METHOD = 'pbkdf2:sha256'


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(USER_NAME_MAX_LENGTH), nullable=False)
    email = db.Column(db.String(EMAIL_MAX_LENGTH), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), default=ROLE_USER)
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=utc_now)

    def to_dict(self):
        """Serialização pública: a senha nunca sai daqui."""
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'role': self.role,
            'active': self.active,
            'created_at': str(self.created_at),
        }

    @staticmethod
    def hash_password(plain):
        return generate_password_hash(plain, method=PASSWORD_HASH_METHOD)

    def set_password(self, plain):
        self.password = self.hash_password(plain)

    def check_password(self, plain):
        return check_password_hash(self.password, plain)

    def is_admin(self):
        return self.role == ROLE_ADMIN

    @classmethod
    def find(cls, user_id):
        return db.session.get(cls, user_id)

    @classmethod
    def find_by_email(cls, email):
        return db.session.scalars(select(cls).where(cls.email == email)).first()

    @classmethod
    def count(cls):
        return db.session.scalar(select(func.count(cls.id)))

    @classmethod
    def list_with_task_totals(cls):
        """Linhas (usuário, total de tarefas, tarefas concluídas) numa consulta."""
        done = func.sum(case((Task.status == STATUS_DONE, 1), else_=0))
        statement = (select(cls, func.count(Task.id), func.coalesce(done, 0))
                     .outerjoin(Task, Task.user_id == cls.id)
                     .group_by(cls.id)
                     .order_by(cls.id))
        return db.session.execute(statement).all()

    @classmethod
    def _keeps_an_active_admin(cls, user_id):
        """Condição: o alvo não é admin ativo, ou existe outro admin ativo."""
        other = aliased(cls)
        another_admin = select(other.id).where(
            other.id != user_id, other.role == ROLE_ADMIN, other.active.is_(True)).exists()
        return or_(cls.role != ROLE_ADMIN, cls.active.is_not(True), another_admin)

    @classmethod
    def update_fields(cls, user_id, values, removes_admin):
        statement = update(cls).where(cls.id == user_id).values(**values)
        if removes_admin:
            statement = statement.where(cls._keeps_an_active_admin(user_id))
        return db.session.execute(
            statement, execution_options={'synchronize_session': False}).rowcount

    @classmethod
    def delete_if_allowed(cls, user_id):
        """Uma única instrução: sem tarefas e sem remover o último admin ativo."""
        has_tasks = select(Task.id).where(Task.user_id == user_id).exists()
        statement = delete(cls).where(
            cls.id == user_id, ~has_tasks, cls._keeps_an_active_admin(user_id))
        return db.session.execute(
            statement, execution_options={'synchronize_session': False}).rowcount
