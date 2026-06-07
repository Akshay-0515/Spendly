# Spec: Profile Page Design

## Overview
Implement the `/profile` route so logged-in users can view their account details — name, email, and join date — in a polished, on-brand page. This step replaces the stub string response with a real template and wires it to the session and database. It also adds a "Profile" link to the navbar for authenticated users. No editing of profile fields is in scope here; this is a read-only display step that establishes the profile surface before later steps add mutability.

## Depends on
- Step 01: Database setup (`users` table with `name`, `email`, `created_at`)
- Step 03: Login and logout (session must carry `user_id`; auth guard pattern established)

## Routes
- `GET /profile` — render the profile page with the current user's details — logged-in only (redirect to `/login` if not authenticated)

## Database changes
No database changes. The `users` table already has `id`, `name`, `email`, and `created_at`.

## Templates
- **Create:** `templates/profile.html` — displays the user's name, email, and member-since date in a styled card. Extends `base.html`. Loads `profile.css` via `{% block head %}`.
- **Modify:** `templates/base.html` — add a "Profile" nav link inside the `{% if session.user_id %}` block, pointing to `url_for('profile')`.

## Files to change
- `app.py` — replace the stub `/profile` route with a real implementation: auth guard, DB lookup by `session['user_id']`, pass user data to template
- `templates/base.html` — add Profile link to the authenticated nav section
- `static/css/profile.css` — create page-specific styles (card layout, avatar placeholder, data rows)

## Files to create
- `templates/profile.html` — profile page template
- `static/css/profile.css` — page-specific styles; never add these to `style.css`

## New dependencies
No new dependencies.

## Rules for implementation
- No SQLAlchemy or ORMs — raw `sqlite3` via `get_db()` only
- Parameterised queries only — never use string formatting in SQL
- Auth guard: if `session.get('user_id')` is falsy, `redirect(url_for('login'))`
- Use CSS variables — never hardcode hex values (use `--ink`, `--accent`, `--paper`, `--surface`, etc.)
- All templates extend `base.html`
- Load `profile.css` via `{% block head %}` in `profile.html`, not via `style.css`
- Pass individual fields to the template (`name`, `email`, `member_since`) — do not pass the raw Row object
- Format `created_at` from the database as a human-readable date (e.g. "June 1, 2026") before passing to the template
- The avatar placeholder must be CSS-only (no external image services, no JS)
- Do not expose the user's `id` or `password_hash` to the template

## Definition of done
- [ ] `GET /profile` while logged in renders the profile page without errors
- [ ] The page displays the correct name for the logged-in user
- [ ] The page displays the correct email for the logged-in user
- [ ] The page displays a formatted member-since date (e.g. "June 1, 2026")
- [ ] Visiting `/profile` while logged out redirects to `/login`
- [ ] After being redirected to login and signing in, the user can reach `/profile`
- [ ] The navbar shows a "Profile" link when logged in
- [ ] The profile page uses `profile.css` for its layout — no inline styles, no additions to `style.css`
- [ ] No raw hex color values appear anywhere in `profile.css` or `profile.html`
- [ ] The page looks consistent with the Spendly design system (fonts, spacing, card style)
