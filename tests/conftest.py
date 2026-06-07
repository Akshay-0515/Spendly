import pytest
import tempfile
import os
from werkzeug.security import generate_password_hash
import database.db as db_module
from app import app as flask_app


@pytest.fixture
def app(monkeypatch, tmp_path):
    db_file = tmp_path / "test.db"
    monkeypatch.setattr(db_module, "DB_PATH", str(db_file))
    with flask_app.app_context():
        db_module.init_db()
    flask_app.config["TESTING"] = True
    flask_app.config["SECRET_KEY"] = "test-secret"
    yield flask_app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def seeded_user_id(app):
    conn = db_module.get_db()
    try:
        cursor = conn.execute(
            "INSERT INTO users (name, email, password_hash, created_at) VALUES (?, ?, ?, ?)",
            ("Demo User", "demo@spendly.com", generate_password_hash("demo123"), "2026-01-15 10:00:00"),
        )
        user_id = cursor.lastrowid
        conn.executemany(
            "INSERT INTO expenses (user_id, amount, category, date, description) VALUES (?, ?, ?, ?, ?)",
            [
                (user_id, 42.50,  "Food",         "2026-06-01", "Groceries at Trader Joe's"),
                (user_id, 15.00,  "Transport",    "2026-06-02", "Uber to downtown"),
                (user_id, 120.00, "Bills",        "2026-06-03", "Electricity bill"),
                (user_id, 65.00,  "Health",       "2026-06-04", "Pharmacy prescription"),
                (user_id, 18.99,  "Entertainment","2026-06-05", "Netflix subscription"),
                (user_id, 89.95,  "Shopping",     "2026-06-06", "New running shoes"),
                (user_id, 12.75,  "Other",        "2026-06-07", "Miscellaneous supplies"),
                (user_id, 55.20,  "Food",         "2026-06-08", "Dinner with friends"),
            ]
        )
        conn.commit()
    finally:
        conn.close()
    return user_id
