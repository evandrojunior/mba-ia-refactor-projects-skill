"""Thin HTTP blueprints for reports and categories."""
from flask import Blueprint, request, jsonify
from controllers.report_controller import ReportController
from middlewares.auth_middleware import requires_admin

report_bp = Blueprint("reports", __name__)


@report_bp.route("/reports/summary", methods=["GET"])
def summary_report():
    report = ReportController.summary()
    return jsonify(report), 200


@report_bp.route("/reports/user/<int:user_id>", methods=["GET"])
def user_report(user_id):
    report = ReportController.user_report(user_id)
    return jsonify(report), 200


@report_bp.route("/categories", methods=["GET"])
def get_categories():
    categories = ReportController.list_categories()
    return jsonify(categories), 200


@report_bp.route("/categories", methods=["POST"])
def create_category():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Dados inválidos"}), 400
    category = ReportController.create_category(data)
    return jsonify(category.to_dict()), 201


@report_bp.route("/categories/<int:cat_id>", methods=["PUT"])
@requires_admin
def update_category(cat_id):
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Dados inválidos"}), 400
    category = ReportController.update_category(cat_id, data)
    return jsonify(category.to_dict()), 200


@report_bp.route("/categories/<int:cat_id>", methods=["DELETE"])
@requires_admin
def delete_category(cat_id):
    ReportController.delete_category(cat_id)
    return jsonify({"message": "Categoria deletada"}), 200
