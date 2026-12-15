"""User use-case orchestration including authentication."""
import re
import threading
from database import db
from models.user import User
from models.task import Task
from config.settings import settings
from utils.exceptions import (
    ValidationError,
    NotFoundError,
    ConflictError,
    UnauthorizedError,
    ForbiddenError,
)
from services.auth_service import create_token
from sqlalchemy.orm import joinedload


_EMAIL_RE = re.compile(r"^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$")

# Critical section for the last-admin guard: check + mutation + commit must be
# atomic, or two concurrent requests could each see two active admins and each
# remove a different one. Process-local — the app runs as a single threaded
# Flask process; a multi-worker deployment would need database-level
# serialization (e.g. SQLite BEGIN IMMEDIATE) instead.
_ADMIN_GUARD_LOCK = threading.Lock()


class UserController:

    @staticmethod
    def list_users():
        users = db.session.query(User).options(joinedload(User.tasks)).all()
        result = []
        for user in users:
            data = user.to_dict()
            data["task_count"] = len(user.tasks)
            result.append(data)
        return result

    @staticmethod
    def get_user(user_id: int):
        user = db.session.get(User, user_id)
        if not user:
            raise NotFoundError("Usuário não encontrado")

        tasks = db.session.query(Task).filter_by(user_id=user_id).all()
        data = user.to_dict()
        data["tasks"] = [task.to_dict() for task in tasks]
        return data

    @staticmethod
    def create_user(data: dict, actor=None):
        if actor is None or not actor.is_admin():
            raise ForbiddenError("Acesso negado: apenas administradores podem criar usuários")

        name = data.get("name")
        email = data.get("email")
        password = data.get("password")
        role = data.get("role", "user")

        if not name or not isinstance(name, str) or not name.strip():
            raise ValidationError("Nome é obrigatório")
        if not email or not isinstance(email, str):
            raise ValidationError("Email é obrigatório")
        if not password or not isinstance(password, str):
            raise ValidationError("Senha é obrigatória")

        if not _EMAIL_RE.match(email):
            raise ValidationError("Email inválido")

        if len(password) < settings.MIN_PASSWORD_LENGTH:
            raise ValidationError(f"Senha deve ter no mínimo {settings.MIN_PASSWORD_LENGTH} caracteres")

        if db.session.query(User).filter_by(email=email).first():
            raise ConflictError("Email já cadastrado")

        if role not in settings.VALID_ROLES:
            raise ValidationError("Role inválido")

        user = User()
        user.name = name.strip()
        user.email = email
        user.set_password(password)
        user.role = role

        db.session.add(user)
        db.session.commit()
        return user

    @staticmethod
    def _active_admin_count() -> int:
        return db.session.query(User).filter_by(role="admin", active=True).count()

    @staticmethod
    def update_user(user_id: int, data: dict, actor=None):
        if actor is None or not actor.is_admin():
            raise ForbiddenError("Acesso negado: apenas administradores podem atualizar usuários")

        with _ADMIN_GUARD_LOCK:
            user = db.session.get(User, user_id)
            if not user:
                raise NotFoundError("Usuário não encontrado")

            # Validate before mutating so a rejected request leaves the session clean.
            if "name" in data:
                if not data["name"] or not isinstance(data["name"], str) or not data["name"].strip():
                    raise ValidationError("Nome é obrigatório")

            if "email" in data:
                if not isinstance(data["email"], str) or not _EMAIL_RE.match(data["email"]):
                    raise ValidationError("Email inválido")
                existing = db.session.query(User).filter_by(email=data["email"]).first()
                if existing and existing.id != user_id:
                    raise ConflictError("Email já cadastrado")

            if "password" in data:
                if not isinstance(data["password"], str) or len(data["password"]) < settings.MIN_PASSWORD_LENGTH:
                    raise ValidationError("Senha muito curta")

            if "role" in data:
                if data["role"] not in settings.VALID_ROLES:
                    raise ValidationError("Role inválido")

            if "active" in data:
                if not isinstance(data["active"], bool):
                    raise ValidationError("Campo active deve ser booleano")

            # Guard: never allow the last active admin to be demoted or deactivated,
            # otherwise no account could manage users anymore (the seed creates a
            # single admin and re-running seed.py destroys existing data).
            new_role = data.get("role", user.role)
            new_active = data.get("active", user.active)
            if user.is_admin() and user.active and (new_role != "admin" or not new_active):
                if UserController._active_admin_count() <= 1:
                    raise ConflictError("Não é possível remover o último administrador ativo")

            if "name" in data:
                user.name = data["name"].strip()

            if "email" in data:
                user.email = data["email"]

            if "password" in data:
                user.set_password(data["password"])

            if "role" in data:
                user.role = data["role"]

            if "active" in data:
                user.active = data["active"]

            db.session.commit()
            return user

    @staticmethod
    def delete_user(user_id: int) -> bool:
        with _ADMIN_GUARD_LOCK:
            user = db.session.get(User, user_id)
            if not user:
                raise NotFoundError("Usuário não encontrado")
            # Same lockout guard as update_user: deleting the last active admin
            # would leave the API without anyone able to manage users.
            if user.is_admin() and user.active and UserController._active_admin_count() <= 1:
                raise ConflictError("Não é possível remover o último administrador ativo")
            # FK ondelete='CASCADE' handles task cleanup atomically
            db.session.delete(user)
            db.session.commit()
            return True

    @staticmethod
    def get_user_tasks(user_id: int):
        user = db.session.get(User, user_id)
        if not user:
            raise NotFoundError("Usuário não encontrado")

        tasks = db.session.query(Task).filter_by(user_id=user_id).all()
        result = []
        for task in tasks:
            data = task.to_dict()
            data["overdue"] = task.is_overdue()
            result.append(data)
        return result

    @staticmethod
    def login(email: str, password: str):
        if not email or not password:
            raise UnauthorizedError("Email e senha são obrigatórios")

        user = db.session.query(User).filter_by(email=email).first()
        if not user or not user.check_password(password):
            raise UnauthorizedError("Credenciais inválidas")

        if not user.active:
            raise ForbiddenError("Usuário inativo")

        return {
            "message": "Login realizado com sucesso",
            "user": user.to_dict(),
            "token": create_token(user.id, user.role),
        }
