import os

# ---- Required environment variables ----

JWT_SECRET = os.environ.get("JWT_SECRET")
if not JWT_SECRET:
    raise RuntimeError("JWT_SECRET is required but not set")

RECIPE_DB_PATH = os.environ.get("RECIPE_DB_PATH")
if not RECIPE_DB_PATH:
    raise RuntimeError("RECIPE_DB_PATH is required but not set")

DEBUG_VALUE = os.environ.get("DEBUG", "false")

# ---- Derived configuration values ----

DATABASE = RECIPE_DB_PATH
DEBUG_FLAG = DEBUG_VALUE.lower() == "true"


class Config:
    DEBUG = DEBUG_FLAG
    TESTING = False
    DATABASE = DATABASE
    JWT_ALGORITHM = "HS256"
    TOKEN_TTL_MINUTES = 60
    SECRET_KEY = JWT_SECRET


class DevelopmentConfig(Config):
    DEBUG = True  # Dev in debug mode


class TestingConfig(Config):
    TESTING = True
    DEBUG = False
    DATABASE = "test_recipes.db"  # different DB file for tests


class ProductionConfig(Config):
    DEBUG = False