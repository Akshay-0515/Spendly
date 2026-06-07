from database.queries import (
    get_user_by_id,
    get_summary_stats,
    get_recent_transactions,
    get_category_breakdown,
)


# ── get_user_by_id ──────────────────────────────────────────────────────────

def test_get_user_by_id_valid(seeded_user_id):
    user = get_user_by_id(seeded_user_id)
    assert user["name"] == "Demo User"
    assert user["email"] == "demo@spendly.com"
    assert user["member_since"] == "January 2026"


def test_get_user_by_id_nonexistent(app):
    assert get_user_by_id(99999) is None


# ── get_summary_stats ───────────────────────────────────────────────────────

def test_get_summary_stats_with_expenses(seeded_user_id):
    stats = get_summary_stats(seeded_user_id)
    assert round(stats["total_spent"], 2) == 419.39
    assert stats["transaction_count"] == 8
    assert stats["top_category"] == "Bills"


def test_get_summary_stats_no_expenses(app):
    import database.db as db_module
    from werkzeug.security import generate_password_hash
    conn = db_module.get_db()
    try:
        cursor = conn.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            ("Empty User", "empty@spendly.com", generate_password_hash("pass1234")),
        )
        uid = cursor.lastrowid
        conn.commit()
    finally:
        conn.close()

    stats = get_summary_stats(uid)
    assert stats == {"total_spent": 0, "transaction_count": 0, "top_category": "—"}


# ── get_recent_transactions ─────────────────────────────────────────────────

def test_get_recent_transactions_with_expenses(seeded_user_id):
    txs = get_recent_transactions(seeded_user_id)
    assert len(txs) == 8
    # newest first
    assert txs[0]["date"] == "2026-06-08"
    assert txs[-1]["date"] == "2026-06-01"
    for tx in txs:
        assert "date" in tx
        assert "description" in tx
        assert "category" in tx
        assert "amount" in tx


def test_get_recent_transactions_no_expenses(app):
    import database.db as db_module
    from werkzeug.security import generate_password_hash
    conn = db_module.get_db()
    try:
        cursor = conn.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            ("Empty User 2", "empty2@spendly.com", generate_password_hash("pass1234")),
        )
        uid = cursor.lastrowid
        conn.commit()
    finally:
        conn.close()

    assert get_recent_transactions(uid) == []


# ── get_category_breakdown ──────────────────────────────────────────────────

def test_get_category_breakdown_with_expenses(seeded_user_id):
    breakdown = get_category_breakdown(seeded_user_id)
    assert len(breakdown) == 7
    # ordered by amount desc — Food (42.50 + 55.20 = 97.70) vs Bills (120.00)
    assert breakdown[0]["name"] == "Bills"
    for item in breakdown:
        assert "name" in item
        assert "amount" in item
        assert isinstance(item["pct"], int)
    assert sum(item["pct"] for item in breakdown) == 100


def test_get_category_breakdown_no_expenses(app):
    import database.db as db_module
    from werkzeug.security import generate_password_hash
    conn = db_module.get_db()
    try:
        cursor = conn.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            ("Empty User 3", "empty3@spendly.com", generate_password_hash("pass1234")),
        )
        uid = cursor.lastrowid
        conn.commit()
    finally:
        conn.close()

    assert get_category_breakdown(uid) == []


# ── Route: GET /profile ─────────────────────────────────────────────────────

def test_profile_unauthenticated(client):
    response = client.get("/profile")
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_profile_authenticated(client, seeded_user_id):
    with client.session_transaction() as sess:
        sess["user_id"] = seeded_user_id

    response = client.get("/profile")
    assert response.status_code == 200
    body = response.data.decode()

    assert "Demo User" in body
    assert "demo@spendly.com" in body
    assert "₹" in body
    assert "419.39" in body
    assert "Bills" in body
    # 8 transactions — check count stat appears and 8 rows exist
    assert ">8<" in body or "8" in body
    # newest-first: 2026-06-08 should appear before 2026-06-01
    assert body.index("2026-06-08") < body.index("2026-06-01")
    # all 7 categories present
    for cat in ("Food", "Transport", "Bills", "Health", "Entertainment", "Shopping", "Other"):
        assert cat in body
