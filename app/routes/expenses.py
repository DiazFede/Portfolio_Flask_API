from datetime import date

from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required
from sqlalchemy import extract, func

from ..extensions import db
from ..models import Expense
from ..schemas import serialize_expense
from ..utils.validation import (
    ValidationError,
    require_iso_date,
    require_positive_number,
    require_text,
)

expenses_bp = Blueprint("expenses", __name__)


def current_user_id() -> int:
    return int(get_jwt_identity())


def expense_query():
    return Expense.query.filter_by(user_id=current_user_id())


def error_response(message: str, status_code: int):
    return jsonify({"message": message}), status_code


def parse_expense_payload(payload: dict, partial: bool = False) -> dict:
    parsed: dict = {}

    try:
        if "title" in payload or not partial:
            parsed["title"] = require_text(payload.get("title"), "title", 2)
        if "amount" in payload or not partial:
            parsed["amount"] = require_positive_number(payload.get("amount"), "amount")
        if "category" in payload or not partial:
            parsed["category"] = require_text(payload.get("category"), "category", 2)
        if "spent_on" in payload or not partial:
            parsed["spent_on"] = require_iso_date(payload.get("spent_on"), "spent_on")
        if "notes" in payload:
            notes = payload.get("notes")
            parsed["notes"] = notes.strip() if isinstance(notes, str) and notes.strip() else None
        elif not partial:
            parsed["notes"] = None
    except ValidationError as error:
        raise ValidationError(str(error)) from error

    return parsed


@expenses_bp.get("")
@jwt_required()
def list_expenses():
    query = expense_query()

    category = request.args.get("category")
    month = request.args.get("month")
    year = request.args.get("year")

    if category:
        query = query.filter(Expense.category.ilike(category.strip()))

    if year:
        query = query.filter(extract("year", Expense.spent_on) == int(year))

    if month:
        query = query.filter(extract("month", Expense.spent_on) == int(month))

    expenses = query.order_by(Expense.spent_on.desc(), Expense.created_at.desc()).all()
    return jsonify({"items": [serialize_expense(expense) for expense in expenses]})


@expenses_bp.post("")
@jwt_required()
def create_expense():
    payload = request.get_json(silent=True) or {}

    try:
        parsed = parse_expense_payload(payload)
    except ValidationError as error:
        return error_response(str(error), 400)

    expense = Expense(user_id=current_user_id(), **parsed)
    db.session.add(expense)
    db.session.commit()

    return jsonify({"item": serialize_expense(expense)}), 201


@expenses_bp.patch("/<int:expense_id>")
@jwt_required()
def update_expense(expense_id: int):
    expense = expense_query().filter_by(id=expense_id).first()
    if not expense:
        return error_response("Expense not found.", 404)

    payload = request.get_json(silent=True) or {}
    try:
        parsed = parse_expense_payload(payload, partial=True)
    except ValidationError as error:
        return error_response(str(error), 400)

    for key, value in parsed.items():
        setattr(expense, key, value)

    db.session.commit()
    return jsonify({"item": serialize_expense(expense)})


@expenses_bp.delete("/<int:expense_id>")
@jwt_required()
def delete_expense(expense_id: int):
    expense = expense_query().filter_by(id=expense_id).first()
    if not expense:
        return error_response("Expense not found.", 404)

    db.session.delete(expense)
    db.session.commit()
    return jsonify({"message": "Expense deleted."})


@expenses_bp.get("/summary")
@jwt_required()
def expenses_summary():
    query = expense_query()

    year = request.args.get("year", type=int)
    month = request.args.get("month", type=int)

    if year:
        query = query.filter(extract("year", Expense.spent_on) == year)
    if month:
        query = query.filter(extract("month", Expense.spent_on) == month)

    total_amount = query.with_entities(func.coalesce(func.sum(Expense.amount), 0)).scalar() or 0
    expense_count = query.count()

    category_rows = (
        query.with_entities(Expense.category, func.coalesce(func.sum(Expense.amount), 0))
        .group_by(Expense.category)
        .order_by(func.sum(Expense.amount).desc())
        .all()
    )

    return jsonify(
        {
            "total_amount": round(total_amount, 2),
            "expense_count": expense_count,
            "categories": [
                {"category": category, "total_amount": round(amount, 2)}
                for category, amount in category_rows
            ],
            "filters": {
                "year": year,
                "month": month,
                "generated_on": date.today().isoformat(),
            },
        }
    )
