from .extensions import db
from .db import get_db


class Recipe(db.Model):
    __tablename__ = "recipes"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String, unique=True, nullable=False)
    ingredients = db.Column(db.Text, nullable=False)
    instructions = db.Column(db.Text, nullable=False, default="")
    is_public = db.Column(db.Integer, nullable=False, default=1)
    user_id = db.Column(db.Integer, nullable=False)


def get_recipe_by_id(recipe_id):
    db_conn = get_db()
    return db_conn.execute(
        "SELECT * FROM recipes WHERE id = ?",
        (recipe_id,),
    ).fetchone()


def list_public_recipes():
    db_conn = get_db()
    return db_conn.execute(
        "SELECT * FROM recipes WHERE is_public = 1 ORDER BY id"
    ).fetchall()


def list_all_recipes():
    db_conn = get_db()
    return db_conn.execute(
        "SELECT * FROM recipes ORDER BY id"
    ).fetchall()


def list_recipes_for_user(user_id):
    db_conn = get_db()
    return db_conn.execute(
        "SELECT * FROM recipes WHERE is_public = 1 OR user_id = ? ORDER BY id",
        (user_id,),
    ).fetchall()


def create_recipe_row(title, ingredients, instructions, is_public, user_id):
    db_conn = get_db()
    cur = db_conn.execute(
        """
        INSERT INTO recipes (title, ingredients, instructions, is_public, user_id)
        VALUES (?, ?, ?, ?, ?)
        """,
        (title, ingredients, instructions, is_public, user_id),
    )
    db_conn.commit()
    return cur.lastrowid


def update_recipe_row(recipe_id, fields, values):
    db_conn = get_db()
    set_clause = ", ".join(fields)
    db_conn.execute(
        f"UPDATE recipes SET {set_clause} WHERE id = ?",
        [*values, recipe_id],
    )
    db_conn.commit()


def delete_recipe_row(recipe_id):
    db_conn = get_db()
    db_conn.execute("DELETE FROM recipes WHERE id = ?", (recipe_id,))
    db_conn.commit()