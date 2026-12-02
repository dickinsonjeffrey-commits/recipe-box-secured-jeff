# Refactor Plan

## Target package layout

recipe_box/
  __init__.py          # app startup + configuration
  auth_routes.py       # login, register endpoints
  recipe_routes.py     # recipe endpoints (CRUD)
  auth_service.py      # token + password logic
  recipe_service.py    # recipe business rules
  db.py                # database connection/helpers


## Public API contract (summary)

The refactor must NOT change:
- HTTP methods and paths listed in README (e.g. `POST /register`, `POST /login`, `GET /recipes`, etc.)
- Who is allowed to call each endpoint (auth/admin rules)
- Expected success status codes and error status codes
- Overall response shapes (e.g. login returns a token in JSON)