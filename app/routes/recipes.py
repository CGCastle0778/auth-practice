from flask import Blueprint, app, jsonify, request, g
import sqlite3
from app import recipe_to_dict
from app.db import get_db
# from app.routes.auth import token_required
from app.services.recipe_service import create_recipe as service_create_recipe
from app.services.recipe_service import update_recipe as service_update_recipe

recipes_bp = Blueprint("recipes", __name__)

@recipes_bp.get("/recipes")
# @token_required
def list_recipes():
    rows = get_db().execute("SELECT * FROM recipes ORDER BY id").fetchall()
    return jsonify([recipe_to_dict(r) for r in rows])


@recipes_bp.get("/recipes/<int:recipe_id>")
# @token_required
def get_recipe(recipe_id):
    row = get_db().execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()
    if row is None:
        return jsonify({"error": "recipe not found"}), 404
    return jsonify(recipe_to_dict(row))


@recipes_bp.post("/recipes")
# @token_required
def create_recipe():
    user_id = g.user_id
    data = request.get_json(silent=True)
    db = get_db()
    
    try:
        row = service_create_recipe(db, user_id, data)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except sqlite3.IntegrityError:
        return jsonify({"error": "a recipe with that title already exists"}), 409

    return jsonify(recipe_to_dict(row)), 201    

@recipes_bp.patch("/recipes/<int:recipe_id>")
# @token_required
def update_recipe(recipe_id):
    user_id = g.user_id
    role = g.role
    db = get_db()

    try:
        row = service_update_recipe(db, recipe_id, user_id, role, request.get_json(silent=True))
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except sqlite3.IntegrityError as e:
        return jsonify({"error": "a recipe with that title already exists"}), 409

    return jsonify(recipe_to_dict(row))

@recipes_bp.delete("/recipes/<int:recipe_id>")
# @token_required
def delete_recipe(recipe_id):
    user_id = g.user_id
    role = g.role
    db = get_db()

    recipe = db.execute(
        "SELECT owner_id FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()
    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404

    if str(recipe["owner_id"]) != str(user_id) and role != "admin":
        return jsonify({"error": "forbidden: you do not have permission to delete this recipe"}), 403

    cur = db.execute("DELETE FROM recipes WHERE id = ?", (recipe_id,))
    db.commit()

    if cur.rowcount == 0:
        return jsonify({"error": "recipe not found"}), 404

    return "", 204

