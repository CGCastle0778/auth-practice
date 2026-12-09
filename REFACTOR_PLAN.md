# Refactor plan

## Responsibility count
app.py currently handles about 7-8 distinct responsibilities:
- users
- recipes
- security (auth + permissions + JWT)
- database access
- configuration and startup
- (more?)

## Target package layout (by layer)

Planned structure (names may adjust later):

recipe_box/
  app.py             # temporary entrypoint during frfactor
  config/            # configuration and startup wiring
  routes/            # HTTP layer (Flask routes, request/response)
  services/          # business rules (who can do what, validations)
  data/              # database access (queries, models, DB helpers)

## Public contract / acceptance list

These endpoints, methods, status codes, and response shapes must stay the same after the refactor.

- 'POST /register'
  - 201 on successful registration
  - 400 on invaild data or duplicate user
  - Response JSON: (e.g {"id: ..., "username": ...})

- 'POST /login'
  - 200 on valid credentials
  - 401 on invalid credentials
  - Response JSON: includes JWT token field (e.g {"access_token": ...})

- 'GET /recipes'
  - 200 on success
  - Returns a list of recipes (fields: id, title, ...)

- 'PATCH /recipes/<id>'
  - 200 on success
  - 404 not found
  - 400 needs JSON body
  - 400 nothing to add
  - 409 already exists

- 'DELETE /recipes/<id>'
  - 204 success deletion
  - 404 not found
  - 403 not forbidden      
      
# "Refactor acceptance: 100% of original auth + recipes requests preserved paths, methods, status codes, and JSON shapes."