from app.extensions import db
from sqlalchemy.exc import IntegrityError

class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="user")
    recipes = db.relationship("Recipe", back_populates="owner")

class Recipe(db.Model):
    __tablename__ = "recipes"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False, unique=True)
    ingredients = db.Column(db.Text, nullable=False)
    instructions = db.Column(db.Text, nullable=False, default="")
    is_public = db.Column(db.Boolean, default=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    owner = db.relationship("User", back_populates="recipes")

def create_recipe_orm(title, ingredients, instructions, is_public, user_id):
    new_recipe = Recipe(title=title, ingredients=ingredients, instructions=instructions, is_public=is_public, user_id=user_id)
    db.session.add(new_recipe)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        raise    
    return new_recipe

def update_recipe_orm(recipe, data):
    if "title" in data:
        recipe.title = data["title"]
    if "ingredients" in data:
        recipe.ingredients = data["ingredients"]
    if "instructions" in data:
        recipe.instructions = data["instructions"]
    if "is_public" in data:
        recipe.is_public = bool(data["is_public"])
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        raise
    return recipe    

def delete_recipe_orm(recipe):
    db.session.delete(recipe)
    db.session.commit()                