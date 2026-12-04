"""Recipe Box API — BE104 course skeleton.

A working Flask + SQLite CRUD API for recipes. It stores data perfectly —
and it trusts everyone. There is no authentication and no authorization yet.
That is the point: you will add both, lesson by lesson, in Units 2 and 3.
"""

from dataclasses import fields
import sqlite3

from flask import Flask, g, jsonify, request
from password_utils import hash_password
from werkzeug.security import check_password_hash
import os
from dotenv import load_dotenv # if not already imported
import jwt
from datetime import datetime, timedelta, timezone

load_dotenv()  # makes sure this runs once at startup

JWT_SECRET = os.getenv("JWT_SECRET")
if not JWT_SECRET:
    raise RuntimeError("JWT_SECRET is not set")

DATABASE = "recipes.db"

app = Flask(__name__)


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db
@app.teardown_appcontext
def close_db(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()

def recipe_to_dict(row):
    return {
        "id": row["id"],
        "title": row["title"],
        "ingredients": row["ingredients"],
        "instructions": row["instructions"],
        "is_public": bool(row["is_public"]),
        "owner_id": row["owner_id"],
    }

@app.get("/")
def hello():
    return jsonify({"message": "Recipe Box API", "recipes": "/recipes"})

@app.get("/recipes")
def list_recipes():
    rows = get_db().execute("SELECT * FROM recipes ORDER BY id").fetchall()
    return jsonify([recipe_to_dict(r) for r in rows])

@app.get("/recipes/<int:recipe_id>")
def get_recipe(recipe_id):
    row = get_db().execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()
    if row is None:
        return jsonify({"error": "recipe not found"}), 404
    return jsonify(recipe_to_dict(row))

@app.post("/recipes")
def create_recipe():
    auth_header = request.headers.get("Authorization", "")

    if not auth_header.startswith("Bearer "):
        return jsonify({"error": "missing or invalid Authorization header"}), 401

    token = auth_header[len("Bearer "):].strip()
    if not token:
        return jsonify({"error": "missing token"}), 401

    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        print("DECODED PAYLOAD:", repr(payload))  # Debugging line
    except jwt.ExpiredSignatureError:
        return jsonify({"error": "token has expired, please login again"}), 401    
    except jwt.InvalidTokenError:
        return jsonify({"error": "invalid token"}), 401
    

    user_id = payload.get("sub")
    print("USER ID FROM TOKEN:", repr(user_id))  # Debugging line

    if not user_id:
        return jsonify({"error": "token missing subject"}), 401
    
    data = request.get_json(silent=True)
    if not data or not data.get("title") or not data.get("ingredients"):
        return jsonify({"error": "title and ingredients are required"}), 400
    db = get_db()
    try:
        cur = db.execute(
            "INSERT INTO recipes (title, ingredients, instructions, is_public, owner_id)"
            " VALUES (?, ?, ?, ?, ?)",
            (
                data["title"],
                data["ingredients"],
                data.get("instructions", ""),
                1 if data.get("is_public", True) else 0, user_id,
            ),
        )
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "a recipe with that title already exists"}), 409
    row = db.execute(
        "SELECT * FROM recipes WHERE id = ?", (cur.lastrowid,)
    ).fetchone()
    return jsonify(recipe_to_dict(row)), 201

@app.post("/register")
def register():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "a JSON body is required"}), 400

    username = (data.get("username") or "").strip()
    password = data.get("password") or ""

    if not username or not password:
        return jsonify({"error": "username and password are required"}), 400

    password_hash = hash_password(password)

    db = get_db()
    try:
        db.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, password_hash),
        )
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "a user with that username already exists"}), 409

    return jsonify({"username": username}), 201

@app.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "a JSON body is required"}), 400

    username = (data.get("username") or "").strip()
    password = data.get("password") or ""

    if not username or not password:
        return jsonify({"error": "username and password are required"}), 400

    db = get_db()
    row = db.execute(
        "SELECT * FROM users WHERE username = ?", (username,)
    ).fetchone()

    if row is None or not check_password_hash(row["password_hash"], password):
        return jsonify({"error": "invalid username or password"}), 401

    # At this point, credentials are valid
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(row["id"]),
        "exp": now + timedelta(hours=1),  # Token expires in 1 hour
    }

    token = jwt.encode(payload, JWT_SECRET, algorithm="HS256")    

    return jsonify({"message": "login successful", "username": username, "token": token}), 200


@app.patch("/recipes/<int:recipe_id>")
def update_recipe(recipe_id):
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
    if not user_id:
        return jsonify({"error": "token missing subject"}), 401

    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "a JSON body is required"}), 400
    fields, values = [], []
    for column in ("title", "ingredients", "instructions"):
        if column in data:
            fields.append(f"{column} = ?")
            values.append(data[column])
    
    if "is_public" in data:
        fields.append("is_public = ?")
        values.append(1 if data["is_public"] else 0)
    
    if not fields:
        return jsonify({"error": "nothing to update"}), 400

    values.append(recipe_id) # for id = ?
    values.append(user_id)  # for owner_id = ?

    db = get_db()
    try:
        cur = db.execute(
            f"UPDATE recipes SET {', '.join(fields)} WHERE id = ? AND owner_id = ? ",
            values
        )
        db.commit()

    except sqlite3.IntegrityError:
        return jsonify({"error": "a recipe with that title already exists"}), 409
    if cur.rowcount == 0:
        # either the recipe doesn't exist or the user is not the owner
        row = db.execute(
            "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
        ).fetchone()
        if row is None:
            return jsonify({"error": "recipe not found"}), 404
        # Recipe exists but owned by someone else
        return jsonify({"error": "forbidden: you do not own this recipe"}), 403

    row = db.execute(
        "SELECT * FROM recipes WHERE id = ? AND owner_id = ?",
        (recipe_id, user_id),
    ).fetchone()
    return jsonify(recipe_to_dict(row))

@app.delete("/recipes/<int:recipe_id>")
def delete_recipe(recipe_id):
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
    if not user_id:
        return jsonify({"error": "token missing subject"}), 401

    db = get_db()

    cur = db.execute(
        "DELETE FROM recipes WHERE id = ? AND owner_id = ?",
        (recipe_id, user_id),
    )
    db.commit()

    if cur.rowcount == 0:
        # Either recipe doesn't exist or user is not the owner
        row = db.execute(
            "SELECT owner_id FROM recipes WHERE id = ?",
            (recipe_id,),
        ).fetchone()
        if row is None:
            return jsonify({"error": "recipe not found"}), 404
        # Recipe exists but owned by someone else
        return jsonify({"error": "forbidden: you do not own this recipe"}), 403

    return "", 204

if __name__ == "__main__":
    app.run(debug=True)
