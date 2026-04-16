from datetime import date


def serialize_user(user) -> dict:
    return {
        "id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "created_at": user.created_at.isoformat(),
    }


def serialize_expense(expense) -> dict:
    return {
        "id": expense.id,
        "title": expense.title,
        "amount": expense.amount,
        "category": expense.category,
        "spent_on": expense.spent_on.isoformat(),
        "notes": expense.notes,
        "created_at": expense.created_at.isoformat(),
        "updated_at": expense.updated_at.isoformat(),
        "user_id": expense.user_id,
    }


def parse_iso_date(value: str) -> date:
    return date.fromisoformat(value)
