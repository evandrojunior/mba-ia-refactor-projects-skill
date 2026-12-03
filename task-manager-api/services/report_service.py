"""Reporting service: aggregates across models to build report payloads.

Fixes the N+1 anti-pattern by using eager loading and SQL aggregation.
"""
from database import db
from models.task import Task
from models.user import User
from models.category import Category
from config.settings import settings
from utils.time import utc_now
from datetime import timedelta
from sqlalchemy.orm import joinedload, subqueryload


class ReportService:

    @staticmethod
    def get_summary():
        total_tasks = db.session.query(Task).count()
        total_users = db.session.query(User).count()
        total_categories = db.session.query(Category).count()

        pending = db.session.query(Task).filter_by(status="pending").count()
        in_progress = db.session.query(Task).filter_by(status="in_progress").count()
        done = db.session.query(Task).filter_by(status="done").count()
        cancelled = db.session.query(Task).filter_by(status="cancelled").count()

        p1 = db.session.query(Task).filter_by(priority=1).count()
        p2 = db.session.query(Task).filter_by(priority=2).count()
        p3 = db.session.query(Task).filter_by(priority=3).count()
        p4 = db.session.query(Task).filter_by(priority=4).count()
        p5 = db.session.query(Task).filter_by(priority=5).count()

        # Single query for all tasks to compute overdue (no per-task loop queries)
        all_tasks = db.session.query(Task).all()
        overdue_list = []
        for task in all_tasks:
            if task.is_overdue():
                overdue_list.append({
                    "id": task.id,
                    "title": task.title,
                    "due_date": str(task.due_date),
                    "days_overdue": (utc_now() - task.due_date).days,
                })

        seven_days_ago = utc_now() - timedelta(days=settings.RECENT_ACTIVITY_DAYS)
        recent_tasks = db.session.query(Task).filter(
            Task.created_at >= seven_days_ago
        ).count()

        recent_done = db.session.query(Task).filter(
            Task.status == "done",
            Task.updated_at >= seven_days_ago,
        ).count()

        # Fix N+1: eager-load tasks per user in a single query
        users = db.session.query(User).options(joinedload(User.tasks)).all()
        user_stats = []
        for user in users:
            tasks = user.tasks
            total = len(tasks)
            completed = sum(1 for task in tasks if task.status == "done")
            user_stats.append({
                "user_id": user.id,
                "user_name": user.name,
                "total_tasks": total,
                "completed_tasks": completed,
                "completion_rate": round((completed / total) * 100, 2) if total > 0 else 0,
            })

        return {
            "generated_at": str(utc_now()),
            "overview": {
                "total_tasks": total_tasks,
                "total_users": total_users,
                "total_categories": total_categories,
            },
            "tasks_by_status": {
                "pending": pending,
                "in_progress": in_progress,
                "done": done,
                "cancelled": cancelled,
            },
            "tasks_by_priority": {
                "critical": p1,
                "high": p2,
                "medium": p3,
                "low": p4,
                "minimal": p5,
            },
            "overdue": {
                "count": len(overdue_list),
                "tasks": overdue_list,
            },
            "recent_activity": {
                "tasks_created_last_7_days": recent_tasks,
                "tasks_completed_last_7_days": recent_done,
            },
            "user_productivity": user_stats,
        }

    @staticmethod
    def get_user_report(user_id):
        user = db.session.get(User, user_id)
        if not user:
            return None

        tasks = db.session.query(Task).filter_by(user_id=user_id).all()

        total = len(tasks)
        done = 0
        pending = 0
        in_progress = 0
        cancelled = 0
        overdue = 0
        high_priority = 0

        for task in tasks:
            if task.status == "done":
                done += 1
            elif task.status == "pending":
                pending += 1
            elif task.status == "in_progress":
                in_progress += 1
            elif task.status == "cancelled":
                cancelled += 1

            if task.priority <= settings.HIGH_PRIORITY_THRESHOLD:
                high_priority += 1

            if task.is_overdue():
                overdue += 1

        return {
            "user": {
                "id": user.id,
                "name": user.name,
                "email": user.email,
            },
            "statistics": {
                "total_tasks": total,
                "done": done,
                "pending": pending,
                "in_progress": in_progress,
                "cancelled": cancelled,
                "overdue": overdue,
                "high_priority": high_priority,
                "completion_rate": round((done / total) * 100, 2) if total > 0 else 0,
            },
        }

    @staticmethod
    def get_categories_with_counts():
        """Fix N+1: eager-load tasks per category in a single query."""
        categories = db.session.query(Category).options(
            subqueryload(Category.tasks)
        ).all()
        result = []
        for category in categories:
            data = category.to_dict()
            data["task_count"] = len(category.tasks)
            result.append(data)
        return result
