from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required

from ..extensions import db
from ..models import User
from ..schemas import serialize_user
from ..utils.security import hash_password, verify_password
from ..utils.validation import ValidationError, require_text

auth_bp = Blueprint("auth", __name__)


def error_response(message: str, status_code: int):
    return jsonify({"message": message}), status_code


@auth_bp.post("/register")
def register():
    payload = request.get_json(silent=True) or {}

    try:
        email = require_text(payload.get("email"), "email", 5).lower()
        password = require_text(payload.get("password"), "password", 8)
        full_name = payload.get("full_name")
        normalized_name = full_name.strip() if isinstance(full_name, str) and full_name.strip() else None
    except ValidationError as error:
        return error_response(str(error), 400)

    if User.query.filter_by(email=email).first():
        return error_response("Email is already registered.", 409)

    user = User(
        email=email,
        password_hash=hash_password(password),
        full_name=normalized_name,
    )
    db.session.add(user)
    db.session.commit()

    access_token = create_access_token(identity=str(user.id))
    return jsonify({"user": serialize_user(user), "access_token": access_token}), 201


@auth_bp.post("/login")
def login():
    payload = request.get_json(silent=True) or {}

    try:
        email = require_text(payload.get("email"), "email", 5).lower()
        password = require_text(payload.get("password"), "password", 8)
    except ValidationError as error:
        return error_response(str(error), 400)

    user = User.query.filter_by(email=email).first()
    if not user or not verify_password(password, user.password_hash):
        return error_response("Invalid email or password.", 401)

    access_token = create_access_token(identity=str(user.id))
    return jsonify({"user": serialize_user(user), "access_token": access_token})


@auth_bp.get("/me")
@jwt_required()
def me():
    user = User.query.get(int(get_jwt_identity()))
    if not user:
        return error_response("User not found.", 404)

    return jsonify({"user": serialize_user(user)})
