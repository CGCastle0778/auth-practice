"""Create and seed recipes.db. Run once after cloning: python init_db.py"""
from app import create_app
from app.extensions import db
from app.models import User, Recipe
import os
from werkzeug.security import generate_password_hash

USERS = [
    ("admin", "admin-pass-123", "admin"),
    ("alice", "alice-pass-123", "user"),
    ("bob", "bob-pass-123", "user"),
]

RECIPES = [
    # (title, ingredients, instructions, is_public, owner username)
    (
        "Shakshuka",
        "eggs, tomatoes, peppers, onion, cumin, paprika",
        "Simmer the sauce, crack in the eggs, cover until just set.",
        1,
        "alice",
    ),
    (
        "Overnight oats",
        "rolled oats, milk, yogurt, chia seeds, honey",
        "Stir everything together and refrigerate overnight.",
        1,
        "bob",
    ),
    (
        "Secret family hot sauce",
        "habaneros, garlic, vinegar, a secret ingredient",
        "If we wrote it down here, it wouldn't be a secret.",
        0,
        "alice",
    ),
]

def main():
    app = create_app("development")

    with app.app_context():
        # Create tables if they don't exist
        db.create_all()

        # Check if users already exist
        if User.query.count() == 0:
            # Create users
            users_by_name = {}
            for username, password, role in USERS:
                user = User(
                    username=username,
                    password_hash=generate_password_hash(password),
                    role=role,
                )
                db.session.add(user)
                users_by_name[username] = user

            db.session.flush()  # assign ids before recipes

            # Create recipes
            for title, ingredients, instructions, is_public, owner in RECIPES:
                recipe = Recipe(
                    title=title,
                    ingredients=ingredients,
                    instructions=instructions,
                    is_public=bool(is_public),
                    user_id=users_by_name[owner].id,
                )
                db.session.add(recipe)

            db.session.commit()

            print(f"Created {len(USERS)} users and {len(RECIPES)} recipes.")
            print(
                "Demo logins: "
                + ", ".join(f"{u} / {p}" for (u, p, _) in USERS)
            )
        else:
            print(f"Database already has users - nothing to do.")


if __name__ == "__main__":
    main()