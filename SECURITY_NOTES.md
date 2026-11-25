# Security baseline – open recipe API
Date: 2026-11-25

## Anonymous actions observed

- GET /recipes
  - Outcome: 200 OK, returns all recipes including one with `"is_public": false` (e.g. "Secret family hot sauce").
  - Security meaning: Any anonymous requester can read all recipes, even ones marked non-public.

- POST /recipes
  - Outcome: 201/200 OK, creates a new recipe like "Malicious test recipe" and returns it with a new id.
  - Security meaning: Any anonymous requester can add data to the recipes database.

- DELETE /recipes/4
  - Outcome: 200/204 or similar, recipe is gone when fetched again.
  - Security meaning: Any anonymous requester can delete recipes from the database.

## Notes

- No login, token, or other identity is required for these actions.
- Correct JSON responses do NOT mean the API is secure; they only show that the API is open and working for anyone.
- Hiding or using obscure URLs would not protect these actions without real access checks.