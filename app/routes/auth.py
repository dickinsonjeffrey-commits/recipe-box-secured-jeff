from flask import Blueprint, jsonify, request

from .. import admin_required, login_required
from ..extensions import limiter
from ..models import User
from ..services.auth_service import (
    login_user_from_data,
    register_user_from_data,
    user_to_dict,
)

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/register")
@limiter.limit("3 per minute")
def register():
    data = request.get_json(silent=True) or {}
    body, status = register_user_from_data(data)
    return jsonify(body), status


@auth_bp.post("/login")
@limiter.limit("3 per minute")
def login():
    data = request.get_json(silent=True) or {}
    body, status = login_user_from_data(data)
    return jsonify(body), status


@auth_bp.get("/users")
@login_required
@admin_required
def list_users():
    # ORM read: list all users ordered by id ASC
    users = User.query.order_by(User.id.asc()).all()
    return jsonify([user_to_dict(u) for u in users]), 200