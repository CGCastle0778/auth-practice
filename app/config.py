import os

class Config:
    
    # shared settings go here
    pass


class DevelopmentConfig(Config):
    # things that are different in development
    DEBUG = os.getenv("DEV_DEBUG", "True").lower() in ("true", "1", "yes")
    # just the filename; we'll join it with instance path later
    DATABASE = os.getenv("DEV_DATABASE", "recipes.db")
    # placeholder; will override in create_app
    SQLALCHEMY_DATABASE_URI = "sqlite:///"
    


class TestingConfig(Config):
    # things that are different in tests
    TESTING = True
    DATABASE = os.getenv("TEST_DATABASE")
    if not DATABASE:
        raise RuntimeError("TEST_DATABASE is not set")


class ProductionConfig(Config):
    # things that are different in production
    DEBUG = False
    DATABASE = os.getenv("PROD_DATABASE")
    if not DATABASE:
        raise RuntimeError("PROD_DATABASE is not set")