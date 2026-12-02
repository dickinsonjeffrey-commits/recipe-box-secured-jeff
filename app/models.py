from .db import get_db


def get_recipe_by_id(recipe_id):
    db = get_db()
    return db.execute(
        "SELECT * FROM recipes WHERE id = ?",
        (recipe_id,),
    ).fetchone()


def list_public_recipes():
    db = get_db()
    return db.execute(
        "SELECT * FROM recipes WHERE is_public = 1 ORDER BY id"
    ).fetchall()


def list_all_recipes():
    db = get_db()
    return db.execute(
        "SELECT * FROM recipes ORDER BY id"
    ).fetchall()


def list_recipes_for_user(user_id):
    db = get_db()
    return db.execute(
        "SELECT * FROM recipes WHERE is_public = 1 OR user_id = ? ORDER BY id",
        (user_id,),
    ).fetchall()


def create_recipe_row(title, ingredients, instructions, is_public, user_id):
    db = get_db()
    cur = db.execute(
        """
        INSERT INTO recipes (title, ingredients, instructions, is_public, user_id)
        VALUES (?, ?, ?, ?, ?)
        """,
        (title, ingredients, instructions, is_public, user_id),
    )
    db.commit()
    return cur.lastrowid


def update_recipe_row(recipe_id, fields, values):
    db = get_db()
    set_clause = ", ".join(fields)
    db.execute(
        f"UPDATE recipes SET {set_clause} WHERE id = ?",
        [*values, recipe_id],
    )
    db.commit()


def delete_recipe_row(recipe_id):
    db = get_db()
    db.execute("DELETE FROM recipes WHERE id = ?", (recipe_id,))
    db.commit()