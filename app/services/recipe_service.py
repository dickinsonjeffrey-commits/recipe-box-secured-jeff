# app/services/recipe_service.py

from typing import List

from flask import g

from ..models import Recipe, list_public_recipes, list_all_recipes, list_recipes_for_user


def list_recipes_for_current_user() -> List[Recipe]:
    """
    Decide which recipes to show based on g.current_user:

    - guest (no current user): public only
    - admin: all recipes
    - normal user: public recipes OR recipes owned by that user
    """
    user = g.current_user

    if user is None:
        # guest
        return list_public_recipes()
    elif user["role"] == "admin":
        # admin sees everything
        return list_all_recipes()
    else:
        # normal logged-in user
        return list_recipes_for_user(user["id"])