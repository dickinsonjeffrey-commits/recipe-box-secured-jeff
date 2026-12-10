import sqlite3

from flask import Blueprint, g, jsonify, request

from .. import get_db, is_owner_or_admin, login_required
from ..models import (
    Recipe,
    get_recipe_by_id,
    list_public_recipes,
    list_all_recipes,
    list_recipes_for_user,
    create_recipe_row,
    update_recipe_row,
    delete_recipe_row,
)
from ..services.recipe_service import list_recipes_for_current_user

recipes_bp = Blueprint("recipes", __name__)


def recipe_to_dict(recipe):
    # Works with ORM Recipe objects
    return {
        "id": recipe.id,
        "title": recipe.title,
        "ingredients": recipe.ingredients,
        "instructions": recipe.instructions,
        "is_public": bool(recipe.is_public),
        "user_id": recipe.user_id,
    }


@recipes_bp.get("")  # HTTP translation: route definition
def list_recipes():
    # delegate "who sees what" logic to the service layer
    recipes = list_recipes_for_current_user()
    return jsonify([recipe_to_dict(r) for r in recipes])  # HTTP translation: build JSON response


@recipes_bp.get("/<int:recipe_id>")  # HTTP translation: route with path parameter
def get_recipe(recipe_id):
    recipe = get_recipe_by_id(recipe_id)  # ORM read: one recipe or None
    if recipe is None:  # business rules: what to do if recipe is missing
        return jsonify({"error": "recipe not found"}), 404  # HTTP translation: error response

    if not recipe.is_public:  # business rules: handling private recipes
        if g.current_user is None:  # HTTP translation: check auth info from request context
            return jsonify({"error": "authentication required"}), 401
        if not is_owner_or_admin(
            {
                "user_id": recipe.user_id,
                "id": recipe.id,
                "is_public": recipe.is_public,
            }
        ):
            return jsonify({"error": "this recipe is private"}), 403

    return jsonify(recipe_to_dict(recipe))  # HTTP translation: success JSON response


@recipes_bp.post("")
@login_required
def create_recipe():
    data = request.get_json(silent=True)
    if not data or not data.get("title") or not data.get("ingredients"):
        return jsonify({"error": "title and ingredients are required"}), 400

    title = data["title"]
    ingredients = data["ingredients"]
    instructions = data.get("instructions", "")
    is_public = 1 if data.get("is_public", True) else 0
    user_id = g.current_user["id"]

    try:
        new_id = create_recipe_row(
            title,
            ingredients,
            instructions,
            is_public,
            user_id,
        )
    except sqlite3.IntegrityError:
        return jsonify({"error": "a recipe with that title already exists"}), 409

    # Fetch via ORM helper for a consistent representation
    recipe = get_recipe_by_id(new_id)
    return jsonify(recipe_to_dict(recipe)), 201


@recipes_bp.patch("/<int:recipe_id>")
@login_required
def update_recipe(recipe_id):
    recipe = get_recipe_by_id(recipe_id)
    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404

    # is_owner_or_admin expects something with "user_id"
    if not is_owner_or_admin(
        {"user_id": recipe.user_id, "id": recipe.id, "is_public": recipe.is_public}
    ):
        return jsonify({"error": "you can only edit your own recipes"}), 403

    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "a JSON body is required"}), 400

    fields, values = [], []
    for column in ("title", "ingredients", "instructions"):
        if column in data:
            fields.append(f"{column} = ?")
            values.append(data[column])
    if "is_public" in data:
        fields.append("is_public = ?")
        values.append(1 if data["is_public"] else 0)
    if not fields:
        return jsonify({"error": "nothing to update"}), 400

    try:
        update_recipe_row(recipe_id, fields, values)
    except sqlite3.IntegrityError:
        return jsonify({"error": "a recipe with that title already exists"}), 409

    # Re-fetch via ORM helper
    updated = get_recipe_by_id(recipe_id)
    return jsonify(recipe_to_dict(updated))


@recipes_bp.delete("/<int:recipe_id>")
@login_required
def delete_recipe(recipe_id):
    recipe = get_recipe_by_id(recipe_id)
    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404

    if not is_owner_or_admin(
        {"user_id": recipe.user_id, "id": recipe.id, "is_public": recipe.is_public}
    ):
        return jsonify({"error": "you can only delete your own recipes"}), 403

    delete_recipe_row(recipe_id)
    return "", 204