# app/routes/auth.py
from flask import Blueprint, jsonify, request, g
from app.services.auth_service import register_user, login_user, get_me
from app import token_required

auth_bp = Blueprint("auth", __name__)

@auth_bp.get("/me")
@token_required
def me():
    # use g.user_id, not the token directly, to get the user info
    result, status_code = get_me(g.user_id)
    return jsonify(result), status_code

@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "a JSON body is required"}), 400

    username = (data.get("username") or "").strip()
    password = data.get("password") or ""

    result, status_code = register_user(username, password)
    return jsonify(result), status_code

@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "a JSON body is required"}), 400

    username = (data.get("username") or "").strip()
    password = data.get("password") or ""

    if not username or not password:
        return jsonify({"error": "username and password are required"}), 400

    result, status_code = login_user(username, password)
    return jsonify(result), status_code

    
