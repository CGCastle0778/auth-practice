from flask import Blueprint, jsonify, request, g
from sqlalchemy.exc import IntegrityError
from app.models import create_recipe_orm, update_recipe_orm, delete_recipe_orm
from app import recipe_to_dict
# from app.routes.auth import token_required
from app.services.recipe_service import get_all_recipes as service_get_all_recipes
from app.services.recipe_service import get_recipe_by_id as service_get_recipe_by_id

recipes_bp = Blueprint("recipes", __name__)

@recipes_bp.get("/recipes")
# @token_required
def list_recipes():
    recipes = service_get_all_recipes()
    return jsonify([recipe_to_dict(r) for r in recipes])


@recipes_bp.get("/recipes/<int:recipe_id>")
# @token_required
def get_recipe(recipe_id):
    recipe = service_get_recipe_by_id(recipe_id)
    if not recipe:
        return jsonify({"error": "recipe not found"}), 404
    return jsonify(recipe_to_dict(recipe))


@recipes_bp.post("/recipes")
# @token_required
def create_recipe():
    user_id = g.user_id
    data = request.get_json(silent=True)
    try:
        new_recipe = create_recipe_orm(
            title=data.get("title"),
            ingredients=data.get("ingredients"),
            instructions=data.get("instructions"),
            is_public=bool(data.get("is_public", True)),
            user_id=user_id
        )
        return jsonify(recipe_to_dict(new_recipe)), 201 
    except ValueError as e:
        return jsonify({"error": str(e)}), 400 
    except IntegrityError:
        return jsonify({"error": "a recipe with that title already exists"}), 409  

@recipes_bp.patch("/recipes/<int:recipe_id>")
# @token_required
def update_recipe(recipe_id):
    user_id = g.user_id
    role = g.role
    data = request.get_json(silent=True)

    recipe = service_get_recipe_by_id(recipe_id)
    if recipe is None:
     return jsonify({"error": "recipe not found"}), 404

    if role != "admin" and recipe.owner.id != user_id:
     return jsonify({"error": "forbidden"}), 403

    try:
       updated = update_recipe_orm(recipe, data)
       return jsonify(recipe_to_dict(updated))
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except IntegrityError:
        return jsonify({"error": "a recipe with that already exists"}), 409

@recipes_bp.delete("/recipes/<int:recipe_id>")
# @token_required
def delete_recipe(recipe_id):
    user_id = g.user_id
    role = g.role

    recipe = service_get_recipe_by_id(recipe_id)
    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404

    if role != "admin" and recipe.owner.id != user_id:
        return jsonify({"error": "forbidden"}), 403

    delete_recipe_orm(recipe)
    return jsonify({"message": "recipe deleted"}), 200

