from .extensions import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String, unique=True, nullable=False)
    password_hash = db.Column(db.String, nullable=False)
    role = db.Column(db.String, nullable=False, default="user")
    recipes = db.relationship("Recipe", back_populates="user")


class Recipe(db.Model):
    __tablename__ = "recipes"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String, unique=True, nullable=False)
    ingredients = db.Column(db.Text, nullable=False)
    instructions = db.Column(db.Text, nullable=False, default="")
    is_public = db.Column(db.Integer, nullable=False, default=1)
    servings = db.Column(db.Integer, nullable=False, default=1)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False,
    )
    user = db.relationship("User", back_populates="recipes")


def get_recipe_by_id(recipe_id):
    """
    ORM read: return a single Recipe object or None.
    """
    return Recipe.query.get(recipe_id)


def list_public_recipes():
    """
    ORM read: all public recipes ordered by id ASC.
    """
    return (
        Recipe.query
        .filter_by(is_public=1)
        .order_by(Recipe.id.asc())
        .all()
    )


def list_all_recipes():
    """
    ORM read: all recipes ordered by id ASC.
    """
    return (
        Recipe.query
        .order_by(Recipe.id.asc())
        .all()
    )


def list_recipes_for_user(user_id):
    """
    ORM read: public recipes OR recipes owned by the given user, ordered by id ASC.
    """
    return (
        Recipe.query
        .filter(
            (Recipe.is_public == 1) |
            (Recipe.user_id == user_id)
        )
        .order_by(Recipe.id.asc())
        .all()
    )