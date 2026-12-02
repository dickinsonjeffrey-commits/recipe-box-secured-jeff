import os

from app import create_app
from app.db import get_db, close_db, init_db


def print_db_path(label, app):
    db_path = app.config.get("DATABASE")
    print(f"{label} DATABASE path: {db_path}")


def count_rows(app, table_name):
    with app.app_context():
        db = get_db()
        cur = db.execute(f"SELECT COUNT(*) FROM {table_name}")
        (count,) = cur.fetchone()
        return count


def main():
    # create a development app instance
    dev_app = create_app("development")
    print_db_path("DEV", dev_app)

    # create a testing app instance
    test_app = create_app("testing")
    print_db_path("TEST", test_app)

    # make sure testing tables exist
    init_db(test_app)

    # show starting row counts in both databases
    try:
        dev_users = count_rows(dev_app, "users")
        dev_recipes = count_rows(dev_app, "recipes")
        print(f"DEV users: {dev_users}, DEV recipes: {dev_recipes}")
    except Exception as e:
        print(f"Could not read DEV counts: {e}")

    try:
        test_users = count_rows(test_app, "users")
        test_recipes = count_rows(test_app, "recipes")
        print(f"TEST users: {test_users}, TEST recipes: {test_recipes}")
    except Exception as e:
        print(f"Could not read TEST counts: {e}")

    # now exercise the testing app with the Flask test client
    with test_app.test_client() as client:
        # 1) register
        register_resp = client.post(
            "/register",
            json={
                "username": "test_user",
                "password": "test_password",
            },
        )
        print("REGISTER status (TEST):", register_resp.status_code)
        print("REGISTER body (TEST):", register_resp.get_json())

        # 2) login
        login_resp = client.post(
            "/login",
            json={
                "username": "test_user",
                "password": "test_password",
            },
        )
        print("LOGIN status (TEST):", login_resp.status_code)
        login_data = login_resp.get_json()
        print("LOGIN body (TEST):", login_data)

        # YOUR API returns "token", not "access_token"
        token = None
        if isinstance(login_data, dict):
            token = login_data.get("token") or login_data.get("access_token")

        if not token:
            print("No token returned from login; cannot list recipes.")
            return

        # 3) list recipes
        recipes_resp = client.get(
            "/recipes",
            headers={"Authorization": f"Bearer {token}"},
        )
        print("LIST RECIPES status (TEST):", recipes_resp.status_code)
        print("LIST RECIPES body (TEST):", recipes_resp.get_json())

    # final counts after testing
    try:
        dev_users = count_rows(dev_app, "users")
        dev_recipes = count_rows(dev_app, "recipes")
        print(f"AFTER TESTING - DEV users: {dev_users}, DEV recipes: {dev_recipes}")
    except Exception as e:
        print(f"Could not read DEV counts after testing: {e}")

    try:
        test_users = count_rows(test_app, "users")
        test_recipes = count_rows(test_app, "recipes")
        print(f"AFTER TESTING - TEST users: {test_users}, TEST recipes: {test_recipes}")
    except Exception as e:
        print(f"Could not read TEST counts after testing: {e}")


if __name__ == "__main__":
    main()