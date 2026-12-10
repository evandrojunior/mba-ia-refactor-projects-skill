"""Notification service: email delivery via SMTP.

All credentials are loaded from config/settings (env vars), never hardcoded.
Stateless (no mutable in-memory notification list — logs events instead).
"""
import smtplib
import logging
from config.settings import settings

logger = logging.getLogger(__name__)


class NotificationService:

    def __init__(self, smtp_user: str = None, smtp_password: str = None):
        self.smtp_host = settings.SMTP_HOST
        self.smtp_port = settings.SMTP_PORT
        self.smtp_user = smtp_user or settings.SMTP_USER
        self.smtp_password = smtp_password or settings.SMTP_PASSWORD

    def send_email(self, to: str, subject: str, body: str) -> bool:
        if not self.smtp_user or not self.smtp_password:
            logger.warning("SMTP not configured — skipping email to %s", to)
            return False
        try:
            server = smtplib.SMTP(self.smtp_host, self.smtp_port)
            server.starttls()
            server.login(self.smtp_user, self.smtp_password)
            message = f"Subject: {subject}\n\n{body}"
            server.sendmail(self.smtp_user, to, message)
            server.quit()
            logger.info("Email sent to %s", to)
            return True
        except Exception as exc:
            logger.error("Failed to send email to %s: %s", to, exc)
            return False

    def notify_task_assigned(self, user, task) -> None:
        subject = f"Nova task atribuída: {task.title}"
        body = (
            f"Olá {user.name},\n\n"
            f"A task '{task.title}' foi atribuída a você.\n\n"
            f"Prioridade: {task.priority}\n"
            f"Status: {task.status}"
        )
        self.send_email(user.email, subject, body)
        logger.info(
            "Task assigned notification processed for user_id=%s task_id=%s",
            user.id,
            task.id,
        )

    def notify_task_overdue(self, user, task) -> None:
        subject = f"Task atrasada: {task.title}"
        body = (
            f"Olá {user.name},\n\n"
            f"A task '{task.title}' está atrasada!\n\n"
            f"Data limite: {task.due_date}"
        )
        self.send_email(user.email, subject, body)
        logger.info(
            "Task overdue notification processed for user_id=%s task_id=%s",
            user.id,
            task.id,
        )
