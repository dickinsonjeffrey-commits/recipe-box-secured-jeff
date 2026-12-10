# app/services/auth_service.py
from werkzeug.security import check_password_hash, generate_password_hash

from .. import db, issue_token
from ..models import User


def user_to_dict(user):
    return {"id": user.id, "username": user.username, "role": user.role}


def register_user_from_data(data):
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""

    if not username or not password:
        return {"error": "username and password are required"}, 400

    if len(password) < 8:
        return {"error": "password must be at least 8 characters"}, 400

    # Check for existing user with same username
    existing = User.query.filter_by(username=username).first()
    if existing is not None:
        return {"error": "that username is taken"}, 409

    # Create new User (record/row) object
    user = User(
        username=username,
        password_hash=generate_password_hash(password),
        role="user",
    )

    # ORM session: stage then commit
    db.session.add(user)   # staged, not yet in the users table (sheet)
    db.session.commit()    # this is when it actually gets written

    return user_to_dict(user), 201


def login_user_from_data(data):
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""

    if not username or not password:
        return {"error": "username and password are required"}, 400

    # ORM query instead of raw SELECT
    user = User.query.filter_by(username=username).first()

    if user is None or not check_password_hash(user.password_hash, password):
        return {"error": "invalid username or password"}, 401

    # issue_token keeps its behavior, just gets a dict-shaped input
    user_payload = {
        "id": user.id,
        "username": user.username,
        "role": user.role,
        "password_hash": user.password_hash,
    }

    return {
        "token": issue_token(user_payload),
        "token_type": "Bearer",
        "expires_in": 60 * 60,
        "user": user_to_dict(user),
    }, 200