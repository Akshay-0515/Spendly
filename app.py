from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from database.db import get_db, init_db, seed_db

app = Flask(__name__)
app.secret_key = "spendly-dev-secret-change-in-prod"

with app.app_context():
    init_db()
    seed_db()


# ------------------------------------------------------------------ #
# Routes                                                              #
# ------------------------------------------------------------------ #

@app.route("/")
def landing():
    return render_template("landing.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        if session.get("user_id"):
            return redirect(url_for("profile"))
        return render_template("register.html")

    name     = request.form.get("name",  "").strip()
    email    = request.form.get("email", "").strip()
    password = request.form.get("password", "")

    if not name:
        return render_template("register.html",
                               error="Please enter your full name.",
                               name=name, email=email)
    if "@" not in email:
        return render_template("register.html",
                               error="Please enter a valid email address.",
                               name=name, email=email)
    if len(password) < 8:
        return render_template("register.html",
                               error="Password must be at least 8 characters.",
                               name=name, email=email)

    password_hash = generate_password_hash(password)

    try:
        with get_db() as conn:
            conn.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                (name, email, password_hash),
            )
    except sqlite3.IntegrityError:
        return render_template("register.html",
                               error="An account with that email already exists.",
                               name=name, email=email)

    return redirect(url_for("register_success"))


@app.route("/register/success")
def register_success():
    return render_template("register_success.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        if session.get("user_id"):
            return redirect(url_for("profile"))
        return render_template("login.html")

    email    = request.form.get("email", "").strip()
    password = request.form.get("password", "")

    if not email or not password:
        return render_template("login.html",
                               error="Invalid email or password.",
                               email=email)

    with get_db() as conn:
        row = conn.execute(
            "SELECT id, name, password_hash FROM users WHERE email = ?",
            (email,)
        ).fetchone()

    if row is None or not check_password_hash(row["password_hash"], password):
        return render_template("login.html",
                               error="Invalid email or password.",
                               email=email)

    session["user_id"]   = row["id"]
    session["user_name"] = row["name"]
    flash(f"Welcome back, {row['name']}!", "success")
    return redirect(url_for("profile"))


# ------------------------------------------------------------------ #
# Placeholder routes — students will implement these                  #
# ------------------------------------------------------------------ #

@app.route("/terms")
def terms():
    return render_template("terms.html")


@app.route("/privacy")
def privacy():
    return render_template("privacy.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("landing"))


@app.route("/profile")
def profile():
    if not session.get("user_id"):
        return redirect(url_for("login"))
    from datetime import datetime
    uid = session["user_id"]
    with get_db() as conn:
        row = conn.execute(
            "SELECT name, email, created_at FROM users WHERE id = ?",
            (uid,)
        ).fetchone()
        total = conn.execute(
            "SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE user_id = ?",
            (uid,)
        ).fetchone()[0]
        count = conn.execute(
            "SELECT COUNT(*) FROM expenses WHERE user_id = ?",
            (uid,)
        ).fetchone()[0]
        categories = conn.execute(
            "SELECT category, SUM(amount) AS subtotal FROM expenses"
            " WHERE user_id = ? GROUP BY category ORDER BY subtotal DESC",
            (uid,)
        ).fetchall()
        recent = conn.execute(
            "SELECT date, description, category, amount FROM expenses"
            " WHERE user_id = ? ORDER BY date DESC, id DESC LIMIT 5",
            (uid,)
        ).fetchall()
    member_since = datetime.strptime(row["created_at"], "%Y-%m-%d %H:%M:%S").strftime("%d %b %Y")
    top_category = categories[0]["category"] if categories else "—"
    initials = "".join(w[0].upper() for w in row["name"].split()[:2])
    return render_template("profile.html",
                           name=row["name"],
                           email=row["email"],
                           member_since=member_since,
                           initials=initials,
                           total=total,
                           count=count,
                           top_category=top_category,
                           categories=categories,
                           recent=recent)


@app.route("/expenses/add")
def add_expense():
    return "Add expense — coming in Step 7"


@app.route("/expenses/<int:id>/edit")
def edit_expense(id):
    return "Edit expense — coming in Step 8"


@app.route("/expenses/<int:id>/delete")
def delete_expense(id):
    return "Delete expense — coming in Step 9"


if __name__ == "__main__":
    app.run(debug=True, port=5001)
