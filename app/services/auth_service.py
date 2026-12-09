# app/services/auth_service.py
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from app.db import get_db
from datetime import datetime, timedelta, timezone
import jwt
from app import JWT_SECRET

def register_user(username, password):
    if not username or not password:
        return {"error": "username and password are required"}, 400

    password_hash = generate_password_hash(password)

    db = get_db()
    try:
        db.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, password_hash),
        )
        db.commit()
    except sqlite3.IntegrityError:
        return {"error": "a user with that username already exists"}, 409

    return {"username": username}, 201

def login_user(username, password):
    db = get_db()
    row = db.execute(
        "SELECT * FROM users WHERE username = ?", (username,)
    ).fetchone()

    if row is None or not check_password_hash(row["password_hash"], password):
        return {"error": "invalid username or password"}, 401

    # same token rules as before
    now = datetime.now(timezone.utc)
    payload = {
        "exp": now + timedelta(hours=1),  # token expires in 1 hour
        "sub": str(row["id"]),
        "role": row["role"]    # issued at time
    }
    token = jwt.encode(
        payload,
        JWT_SECRET,
        algorithm="HS256"
    )

    return {"message": "login successful", "username": username, "token": token}, 200

def get_me(user_id):
    db = get_db()
    row = db.execute(
        "SELECT id, username, role FROM users WHERE id = ?", (user_id,)
    ).fetchone()

    if row is None:
        return {"error": "user not found"}, 404

    return {"id": row["id"], "username": row["username"], "role": row["role"]}, 200