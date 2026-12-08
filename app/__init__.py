"""Recipe Box API — BE104 course skeleton.

A working Flask + SQLite CRUD API for recipes.
"""

import os
import sqlite3
from datetime import datetime, timedelta, timezone
from functools import wraps

import jwt
from dotenv import load_dotenv
from flask import Flask, app, g, jsonify, request, current_app
from password_utils import hash_password
from werkzeug.security import check_password_hash
from .config import Config, DevelopmentConfig, TestingConfig, ProductionConfig

config_options = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}

load_dotenv()

JWT_SECRET = os.getenv("JWT_SECRET")
if not JWT_SECRET:
    raise RuntimeError("JWT_SECRET is not set")


def token_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "missing or invalid Authorization header"}), 401

        token = auth_header[len("Bearer "):].strip()
        if not token:
            return jsonify({"error": "missing token"}), 401

        try:
            payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "token has expired, please login again"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "invalid token"}), 401

        user_id = payload.get("sub")
        role = payload.get("role")

        if not user_id:
            return jsonify({"error": "token missing subject"}), 401

        g.user_id = str(user_id)
        g.role = role

        return f(*args, **kwargs)

    return decorated_function


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def recipe_to_dict(row):
    return {
        "id": row["id"],
        "title": row["title"],
        "ingredients": row["ingredients"],
        "instructions": row["instructions"],
        "is_public": bool(row["is_public"]),
        "owner_id": row["owner_id"],
    }


def create_app(config_name):
    app = Flask(__name__)

    config_class = config_options[config_name]
    app.config.from_object(config_class)

    from app.routes.recipes import recipes_bp
    from app.routes.auth import auth_bp

    app.register_blueprint(recipes_bp)   
    app.register_blueprint(auth_bp)

    @app.teardown_appcontext
    def close_db(exception):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    @app.get("/")
    def hello():
        return jsonify({"message": "Recipe Box API", "recipes": "/recipes"})

    
    return app