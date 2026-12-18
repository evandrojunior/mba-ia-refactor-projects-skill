from datetime import timedelta

from config.constants import (HIGH_PRIORITY_LIMIT, PRIORITY_LABELS, RECENT_ACTIVITY_DAYS,
                              TASK_STATUSES)
from models.category import Category
from models.task import Task
from models.user import User
from services.task_service import completion_rate, summarize
from services.user_service import get_existing
from utils.clock import utc_now


def summary_report():
    now = utc_now()
    since = now - timedelta(days=RECENT_ACTIVITY_DAYS)
    tasks = Task.list_all()
    totals = summarize(tasks)

    by_priority = {label: 0 for label in PRIORITY_LABELS.values()}
    for task in tasks:
        if task.priority in PRIORITY_LABELS:
            by_priority[PRIORITY_LABELS[task.priority]] += 1

    overdue = [
        {'id': task.id, 'title': task.title, 'due_date': str(task.due_date),
         'days_overdue': (now - task.due_date).days}
        for task in tasks if task.is_overdue()
    ]
    productivity = [
        {'user_id': user.id, 'user_name': user.name, 'total_tasks': total,
         'completed_tasks': done, 'completion_rate': completion_rate(done, total)}
        for user, total, done in User.list_with_task_totals()
    ]

    return {
        'generated_at': str(now),
        'overview': {
            'total_tasks': totals['total'],
            'total_users': User.count(),
            'total_categories': Category.count(),
        },
        'tasks_by_status': {status: totals[status] for status in TASK_STATUSES},
        'tasks_by_priority': by_priority,
        'overdue': {'count': len(overdue), 'tasks': overdue},
        'recent_activity': {
            'tasks_created_last_7_days': Task.count_created_since(since),
            'tasks_completed_last_7_days': Task.count_done_since(since),
        },
        'user_productivity': productivity,
    }


def user_report(user_id):
    user = get_existing(user_id)
    tasks = Task.list_all(owner_id=user_id)
    statistics = summarize(tasks)
    statistics['total_tasks'] = statistics.pop('total')
    statistics['high_priority'] = sum(task.priority <= HIGH_PRIORITY_LIMIT for task in tasks)
    return {
        'user': {'id': user.id, 'name': user.name, 'email': user.email},
        'statistics': statistics,
    }
