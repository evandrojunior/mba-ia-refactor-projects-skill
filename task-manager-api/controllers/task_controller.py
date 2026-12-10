"""Task use-case orchestration."""
from database import db
from models.task import Task
from models.user import User
from models.category import Category
from config.settings import settings
from utils.exceptions import ValidationError, NotFoundError
from sqlalchemy.orm import joinedload
from datetime import datetime


class TaskController:

    @staticmethod
    def list_tasks():
        tasks = (
            db.session.query(Task)
            .options(joinedload(Task.user), joinedload(Task.category))
            .all()
        )
        result = []
        for task in tasks:
            data = task.to_dict()
            data["overdue"] = task.is_overdue()
            data["user_name"] = task.user.name if task.user else None
            data["category_name"] = task.category.name if task.category else None
            result.append(data)
        return result

    @staticmethod
    def get_task(task_id: int):
        task = db.session.get(Task, task_id)
        if not task:
            raise NotFoundError("Task não encontrada")
        data = task.to_dict()
        data["overdue"] = task.is_overdue()
        return data

    @staticmethod
    def create_task(data: dict):
        title = data.get("title")
        if not title:
            raise ValidationError("Título é obrigatório")
        if len(title) < settings.MIN_TITLE_LENGTH:
            raise ValidationError("Título muito curto")
        if len(title) > settings.MAX_TITLE_LENGTH:
            raise ValidationError("Título muito longo")

        status = data.get("status", "pending")
        if status not in settings.VALID_STATUSES:
            raise ValidationError("Status inválido")

        priority = data.get("priority", settings.DEFAULT_PRIORITY)
        if isinstance(priority, bool) or not isinstance(priority, int) or priority < 1 or priority > 5:
            raise ValidationError("Prioridade deve ser entre 1 e 5")

        user_id = data.get("user_id")
        if user_id and not db.session.get(User, user_id):
            raise NotFoundError("Usuário não encontrado")

        category_id = data.get("category_id")
        if category_id and not db.session.get(Category, category_id):
            raise NotFoundError("Categoria não encontrada")

        task = Task()
        task.title = title
        task.description = data.get("description", "")
        task.status = status
        task.priority = priority
        task.user_id = user_id
        task.category_id = category_id

        due_date_str = data.get("due_date")
        if due_date_str:
            try:
                task.due_date = datetime.strptime(due_date_str, "%Y-%m-%d")
            except (ValueError, TypeError):
                raise ValidationError("Formato de data inválido. Use YYYY-MM-DD")

        tags = data.get("tags")
        if tags:
            task.tags = ",".join(tags) if isinstance(tags, list) else tags

        db.session.add(task)
        db.session.commit()
        return task

    @staticmethod
    def update_task(task_id: int, data: dict):
        task = db.session.get(Task, task_id)
        if not task:
            raise NotFoundError("Task não encontrada")

        if "title" in data:
            title = data["title"]
            if len(title) < settings.MIN_TITLE_LENGTH:
                raise ValidationError("Título muito curto")
            if len(title) > settings.MAX_TITLE_LENGTH:
                raise ValidationError("Título muito longo")
            task.title = title

        if "description" in data:
            task.description = data["description"]

        if "status" in data:
            if data["status"] not in settings.VALID_STATUSES:
                raise ValidationError("Status inválido")
            task.status = data["status"]

        if "priority" in data:
            if isinstance(data["priority"], bool) or not isinstance(data["priority"], int) or data["priority"] < 1 or data["priority"] > 5:
                raise ValidationError("Prioridade deve ser entre 1 e 5")
            task.priority = data["priority"]

        if "user_id" in data:
            if data["user_id"] and not db.session.get(User, data["user_id"]):
                raise NotFoundError("Usuário não encontrado")
            task.user_id = data["user_id"]

        if "category_id" in data:
            if data["category_id"] and not db.session.get(Category, data["category_id"]):
                raise NotFoundError("Categoria não encontrada")
            task.category_id = data["category_id"]

        if "due_date" in data:
            if data["due_date"]:
                try:
                    task.due_date = datetime.strptime(data["due_date"], "%Y-%m-%d")
                except (ValueError, TypeError):
                    raise ValidationError("Formato de data inválido")
            else:
                task.due_date = None

        if "tags" in data:
            tags = data["tags"]
            task.tags = ",".join(tags) if isinstance(tags, list) else tags

        db.session.commit()
        return task

    @staticmethod
    def delete_task(task_id: int) -> bool:
        task = db.session.get(Task, task_id)
        if not task:
            raise NotFoundError("Task não encontrada")
        db.session.delete(task)
        db.session.commit()
        return True

    @staticmethod
    def search_tasks(query: str, status: str, priority: str, user_id: str):
        q = (
            db.session.query(Task)
            .options(joinedload(Task.user), joinedload(Task.category))
        )

        if query:
            q = q.filter(
                db.or_(
                    Task.title.like(f"%{query}%"),
                    Task.description.like(f"%{query}%"),
                )
            )
        if status:
            q = q.filter(Task.status == status)
        if priority:
            try:
                q = q.filter(Task.priority == int(priority))
            except (ValueError, TypeError):
                raise ValidationError("Prioridade inválida")
        if user_id:
            try:
                q = q.filter(Task.user_id == int(user_id))
            except (ValueError, TypeError):
                raise ValidationError("user_id inválido")

        results = q.all()
        output = []
        for task in results:
            data = task.to_dict()
            data["overdue"] = task.is_overdue()
            data["user_name"] = task.user.name if task.user else None
            data["category_name"] = task.category.name if task.category else None
            output.append(data)
        return output

    @staticmethod
    def get_stats():
        total = db.session.query(Task).count()
        pending = db.session.query(Task).filter_by(status="pending").count()
        in_progress = db.session.query(Task).filter_by(status="in_progress").count()
        done = db.session.query(Task).filter_by(status="done").count()
        cancelled = db.session.query(Task).filter_by(status="cancelled").count()

        all_tasks = db.session.query(Task).all()
        overdue_count = sum(1 for task in all_tasks if task.is_overdue())

        return {
            "total": total,
            "pending": pending,
            "in_progress": in_progress,
            "done": done,
            "cancelled": cancelled,
            "overdue": overdue_count,
            "completion_rate": round((done / total) * 100, 2) if total > 0 else 0,
        }
