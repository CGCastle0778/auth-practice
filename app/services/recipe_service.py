import sqlite3

# app/services/recipe_service.py
from app.models import Recipe

def get_all_recipes():
    return Recipe.query.order_by(Recipe.id.asc()).all()

def get_recipe_by_id(recipe_id):
    return Recipe.query.filter_by(id=recipe_id).first()

def create_recipe(db, user_id, data):
    title = (data or {}).get("title")
    ingredients = (data or {}).get("ingredients")

    if not title or not ingredients:
        raise ValueError("title and ingredients are required")

    cur = db.execute(
        """
        INSERT INTO recipes (title, ingredients, instructions, is_public, user_id)
        VALUES (?, ?, ?, ?, ?)""",
        (title, ingredients, data.get("instructions"), data.get("is_public"), user_id),
    )
    db.commit()

    row = db.execute(
        "SELECT * FROM recipes WHERE id = ?", (cur.lastrowid,)
    ).fetchone()
    return dict(row)

def update_recipe(db, recipe_id, user_id, role, data):
    recipe = db.execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()
    if recipe is None:
        raise ValueError("recipe not found")

    if str(recipe["owner_id"]) != str(user_id) and role != "admin":
        raise PermissionError("forbidden: you do not have permission to update this recipe")

    fields, values = [], []
    for column in ("title", "ingredients", "instructions"):
        if column in data:
            fields.append(f"{column} = ?")
            values.append(data[column])

    if "is_public" in data:
        fields.append("is_public = ?")
        values.append(1 if data["is_public"] else 0)

    if not fields:
        raise ValueError("nothing to update")

    values.append(recipe_id)
    try:
        db.execute(
            f"UPDATE recipes SET {', '.join(fields)} WHERE id = ?",
            values,
        )
        db.commit()
    except sqlite3.IntegrityError:
        raise ValueError("a recipe with that title already exists")

    row = db.execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()
    return dict(row)