# app/services/auth_service.py
import sqlite3
from werkzeug.security import check_password_hash, generate_password_hash

from ..db import get_db
from .. import issue_token


def user_to_dict(row):
    return {"id": row["id"], "username": row["username"], "role": row["role"]}


def register_user_from_data(data):
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""

    if not username or not password:
        return {"error": "username and password are required"}, 400

    if len(password) < 8:
        return {"error": "password must be at least 8 characters"}, 400

    db = get_db()
    try:
        cur = db.execute(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, 'user')",
            (username, generate_password_hash(password)),
        )
        db.commit()
    except sqlite3.IntegrityError:
        return {"error": "that username is taken"}, 409

    row = db.execute("SELECT * FROM users WHERE id = ?", (cur.lastrowid,)).fetchone()
    return user_to_dict(row), 201


def login_user_from_data(data):
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""

    if not username or not password:
        return {"error": "username and password are required"}, 400

    row = get_db().execute(
        "SELECT * FROM users WHERE username = ?", (username,)
    ).fetchone()

    if row is None or not check_password_hash(row["password_hash"], password):
        return {"error": "invalid username or password"}, 401

    return {
        "token": issue_token(row),
        "token_type": "Bearer",
        "expires_in": 60 * 60,
        "user": user_to_dict(row),
    }, 200