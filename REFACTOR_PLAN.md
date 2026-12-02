# Refactor Plan

## Target package layout

recipe-box-secured/
  app/
    __init__.py          # app startup + configuration + blueprints
    config.py            # configuration classes
    db.py                # database connection/helpers
    models.py            # data structures (rows/records)
    routes/
      auth.py            # login, register, auth-protected user endpoints
      recipes.py         # recipe endpoints (CRUD)
    services/
      __init__.py        # marks services as a package
      auth_service.py    # auth business rules + database operations

## Public API contract (summary)

The refactor must NOT change:
- HTTP methods and paths used by the client (e.g. `POST /register`, `POST /login`, `GET /recipes`, etc.)
- Who is allowed to call each endpoint (auth/admin rules)
- Expected success status codes and error status codes
- Overall response shapes (e.g. login returns a token in JSON, recipes returns a list of recipes)