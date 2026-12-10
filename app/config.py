import os

from dotenv import load_dotenv

load_dotenv()


class Config:
    JWT_SECRET = os.environ.get("JWT_SECRET")
    JWT_ALGORITHM = "HS256"
    TOKEN_TTL_MINUTES = 60

    # Base database path; default to instance/recipes.db for development.
    # Make it ABSOLUTE so Flask, sqlite3, and SQLAlchemy all point at the same file.
    _default_db = os.path.join("instance", "recipes.db")
    DATABASE = os.path.abspath(os.environ.get("DATABASE_PATH", _default_db))

    # SQLAlchemy uses the same absolute path
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{DATABASE}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    DEBUG = os.environ.get("FLASK_DEBUG") == "1"

    # Cache settings
    CACHE_TYPE = "SimpleCache"
    CACHE_DEFAULT_TIMEOUT = 60  # seconds


class DevelopmentConfig(Config):
    DEBUG = True


class TestingConfig(Config):
    TESTING = True
    # Separate DB for tests; also make it absolute
    _default_test_db = "test_recipes.db"
    DATABASE = os.path.abspath(os.environ.get("TEST_DATABASE_PATH", _default_test_db))
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{DATABASE}"


class ProductionConfig(Config):
    DEBUG = False


config_by_name = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}