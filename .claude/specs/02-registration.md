# Spec: Registration

## Overview
Implement user registration so visitors can create a Spendly account. The `/register` route currently only renders a static form — this step wires it up to accept POST submissions, validate input, hash the password, persist the user to SQLite, and redirect to a success message (or back to the form with an inline error) and redirect to the login page. This is the first auth step and is a prerequisite for login, sessions, and all protected routes.

## Depends on
- Step 01: Database setup (`init_db()` and the `users` table must exist)

## Routes
- `GET /register` — render the registration form — public
- `POST /register` — process form submission, insert user, redirect on success — public

## Database changes
No database changes. The `users` table created in Step 01 already has all required columns: `id`, `name`, `email`, `password_hash`, `created_at`.

## Templates
- **Modify:** `templates/register.html` — form already exists and posts to `/register`; no structural changes needed. The template already renders `{{ error }}` for inline error display. Ensure the `name` input value is re-populated on validation failure so the user doesn't retype it.

## Files to change
- `app.py` — convert `register` route from GET-only to GET+POST; add form handling, validation, DB insert, and redirect logic
- `templates/register.html` — re-populate `name` and `email` field values on failed submission (add `value="{{ name }}"` / `value="{{ email }}"`)

## Files to create
- `templates/register_success.html` — simple confirmation page telling the user their account was created, with a link to `/login`

## New dependencies
No new dependencies. `werkzeug.security.generate_password_hash` is already available.

## Rules for implementation
- No SQLAlchemy or ORMs — raw `sqlite3` via `get_db()` only
- Parameterised queries only — never use string formatting in SQL
- Passwords hashed with `werkzeug.security.generate_password_hash` before insert
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- Use `flask.session` for nothing yet — registration does not log the user in
- Redirect to `register_success` using `redirect(url_for('register_success'))` after a successful insert
- On any validation failure, re-render `register.html` with the `error` message and the submitted `name`/`email` values pre-filled

## Validation rules (server-side)
1. `name` — required, strip whitespace, must not be empty after strip
2. `email` — required, must contain `@` (basic check is sufficient)
3. `password` — required, minimum 8 characters
4. Email uniqueness — attempt insert; catch `sqlite3.IntegrityError` to surface "An account with that email already exists."

## Definition of done
- [ ] `GET /register` renders the form (existing behaviour preserved)
- [ ] Submitting the form with valid data inserts a new row in `users` with a hashed password
- [ ] After successful insert the user is redirected to `/register/success` (or a named success route)
- [ ] The success page shows a confirmation message and a "Sign in" link to `/login`
- [ ] Submitting with an empty name shows an inline error without crashing
- [ ] Submitting with a password shorter than 8 characters shows an inline error
- [ ] Submitting with a duplicate email shows "An account with that email already exists." inline
- [ ] On a failed submission the name and email fields are pre-filled with what the user typed
- [ ] Passwords are never stored in plaintext — confirm via `SELECT password_hash FROM users` in sqlite3 shell
- [ ] No raw SQL strings use f-strings or `%` formatting
