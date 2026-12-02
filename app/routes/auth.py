from flask import Blueprint, g, jsonify, request

from .. import admin_required, get_db, login_required
from ..services.auth_service import (
    register_user_from_data,
    login_user_from_data,
    user_to_dict,
)

auth_bp = Blueprint("auth", __name__)


@auth_bp.get("/")
def hello():
    return jsonify(
        {
            "message": "Recipe Box API (secured)",
            "recipes": "/recipes",
            "register": "POST /register",
            "login": "POST /login",
            "me": "GET /me",
        }
    )


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    result, status_code = register_user_from_data(data)
    return jsonify(result), status_code


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    result, status_code = login_user_from_data(data)
    return jsonify(result), status_code


@auth_bp.get("/me")
@login_required
def me():
    # g.current_user is already set by your middleware
    return jsonify(user_to_dict(g.current_user)), 200


@auth_bp.get("/users")
@admin_required
def list_users():
    rows = get_db().execute("SELECT * FROM users ORDER BY id").fetchall()
    return jsonify([user_to_dict(r) for r in rows])