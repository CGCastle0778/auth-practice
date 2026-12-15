# app/services/auth_service.py
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta, timezone
from sqlalchemy.exc import IntegrityError
from app.extensions import db
from app.models import User
import jwt
from app import JWT_SECRET

def register_user(username, password, role="user"):
    if not username or not password:
        return {"error": "username and password are required"}, 400
    password_hash = generate_password_hash(password)
    user = User(username=username, password_hash=password_hash, role=role)
    db.session.add(user)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return {"error": "a user with that username already exists"}, 409
    return {"username": username}, 201

def login_user(username, password):
    user = User.query.filter_by(username=username).first()
    if user is None or not check_password_hash(user.password_hash, password):
        return {"error": "invalid username or password"}, 401
    now = datetime.now(timezone.utc)
    payload = {
        "exp": now + timedelta(hours=1),
        "sub": str(user.id),
        "role": user.role,
    }
    token = jwt.encode(payload, JWT_SECRET, algorithm="HS256")
    return {"message": "login successful", "username": username, "token": token}, 200

def get_me(user_id):
    user = User.query.filter_by(id=user_id).first()
    if user is None:
        return{"error": "user not found"}, 404

    return {"id": user.id, "username": user.username, "role": user.role}, 200