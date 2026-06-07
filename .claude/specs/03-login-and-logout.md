# Spec: Login and Logout

## Overview
Implement login and logout so registered users can authenticate and end their session. The `/login` route currently renders a static form — this step wires it to accept POST submissions, verify credentials against the `users` table, set a Flask session cookie on success, and redirect to the dashboard (or back to the form with an inline error). The `/logout` route clears the session and redirects to the landing page. This step gates all future protected routes (profile, expenses) behind a real auth check.

## Depends on
- Step 01: Database setup (`users` table must exist)
- Step 02: Registration (at least one user must exist to log in with)

## Routes
- `GET /login` — render the login form — public
- `POST /login` — validate credentials, set session, redirect — public
- `GET /logout` — clear session, redirect to `/` — logged-in (safe to call even if not logged in)

## Database changes
No database changes. The `users` table already has `email` and `password_hash`.

## Templates
- **Modify:** `templates/login.html` — convert to a real POST form; add `{{ error }}` inline error display; re-populate the `email` field value on failure
- **Modify:** `templates/base.html` — update the navbar so it shows a "Log out" link when `session.user_id` is set, and "Log in" / "Register" links when it is not

## Files to change
- `app.py` — add `secret_key`; convert `login` route to GET+POST with credential check and session write; implement `logout` route to clear session and redirect
- `templates/login.html` — add POST action, error display, and email value re-population
- `templates/base.html` — conditional nav links based on session state

## Files to create
No new files.

## New dependencies
No new dependencies. `werkzeug.security.check_password_hash` and `flask.session` are already available.

## Rules for implementation
- No SQLAlchemy or ORMs — raw `sqlite3` via `get_db()` only
- Parameterised queries only — never use string formatting in SQL
- Passwords verified with `werkzeug.security.check_password_hash` — never compare plaintext
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- `app.secret_key` must be set before any session use — use `os.urandom(24)` or a hardcoded dev string
- Store only `user_id` and `user_name` in the session (not the full row)
- On login failure show a generic error: "Invalid email or password." — do not reveal which field was wrong
- `logout` must call `session.clear()` then `redirect(url_for('landing'))`
- After successful login redirect to `url_for('landing')` for now (dashboard comes in a later step)

## Validation rules (server-side, POST /login)
1. `email` — required, strip whitespace
2. `password` — required
3. Look up user by email; if not found → generic error
4. If found, call `check_password_hash(row['password_hash'], password)`; if False → generic error
5. On success: `session['user_id'] = row['id']`, `session['user_name'] = row['name']`, then redirect

## Definition of done
- [ ] `GET /login` renders the form
- [ ] Submitting valid credentials sets the session and redirects to `/`
- [ ] Submitting an unknown email shows "Invalid email or password." inline
- [ ] Submitting the correct email with a wrong password shows "Invalid email or password." inline
- [ ] On a failed login the email field is pre-filled with what the user typed
- [ ] `GET /logout` clears the session and redirects to the landing page
- [ ] After logout, visiting `/logout` again does not crash
- [ ] The navbar shows "Log out" when logged in and "Log in" / "Register" when logged out
- [ ] `session` never contains the password or password hash
- [ ] `app.secret_key` is set so sessions survive across requests
