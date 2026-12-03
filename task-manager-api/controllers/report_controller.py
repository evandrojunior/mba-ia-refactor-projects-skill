"""Report and category use-case orchestration."""
from database import db
from models.category import Category
from config.settings import settings
from utils.exceptions import ValidationError, NotFoundError
from services.report_service import ReportService


class ReportController:

    @staticmethod
    def summary():
        return ReportService.get_summary()

    @staticmethod
    def user_report(user_id: int):
        report = ReportService.get_user_report(user_id)
        if report is None:
            raise NotFoundError("Usuário não encontrado")
        return report

    @staticmethod
    def list_categories():
        return ReportService.get_categories_with_counts()

    @staticmethod
    def create_category(data: dict):
        name = data.get("name")
        if not name:
            raise ValidationError("Nome é obrigatório")

        category = Category()
        category.name = name
        category.description = data.get("description", "")
        category.color = data.get("color", settings.DEFAULT_COLOR)

        db.session.add(category)
        db.session.commit()
        return category

    @staticmethod
    def update_category(cat_id: int, data: dict):
        category = db.session.get(Category, cat_id)
        if not category:
            raise NotFoundError("Categoria não encontrada")

        if "name" in data:
            category.name = data["name"]
        if "description" in data:
            category.description = data["description"]
        if "color" in data:
            category.color = data["color"]

        db.session.commit()
        return category

    @staticmethod
    def delete_category(cat_id: int) -> bool:
        category = db.session.get(Category, cat_id)
        if not category:
            raise NotFoundError("Categoria não encontrada")
        db.session.delete(category)
        db.session.commit()
        return True
