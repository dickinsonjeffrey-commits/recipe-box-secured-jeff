import os

from dotenv import load_dotenv

load_dotenv()


class Config:
    JWT_SECRET = os.environ.get("JWT_SECRET")
    JWT_ALGORITHM = "HS256"
    TOKEN_TTL_MINUTES = 60
    # default to instance/recipes.db for development
    DATABASE = os.environ.get("DATABASE_PATH", "instance/recipes.db")
    # SQLAlchemy uses the same database path
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{DATABASE}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    DEBUG = os.environ.get("FLASK_DEBUG") == "1"


class DevelopmentConfig(Config):
    DEBUG = True


class TestingConfig(Config):
    TESTING = True
    DATABASE = os.environ.get("TEST_DATABASE_PATH", "test.db")
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{DATABASE}"


class ProductionConfig(Config):
    DEBUG = False


config_by_name = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}