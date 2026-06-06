# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this project is

**Spendly** is a Flask-based personal expense tracker. The `src/` directory and `package.json` are leftover scaffolding from Create React App and are not part of the active application — ignore them. The real app lives in `app.py`, `templates/`, `static/`, and `database/`.

## Running the app

```bash
python app.py        # starts Flask dev server at http://127.0.0.1:5001
```

## Running tests

```bash
pytest               # run all tests
pytest tests/test_foo.py::test_bar   # run a single test
```

Dependencies: `pip install -r requirements.txt` (Flask, Werkzeug, pytest, pytest-flask).

## Architecture

### Request flow

```
Browser → Flask route (app.py) → Jinja2 template (templates/) → rendered HTML
                                        ↕
                              SQLite via database/db.py
```

### Key files

- **`app.py`** — all routes. Currently has working routes for `/`, `/register`, `/login`, `/terms`, `/privacy`, and several stub routes (`/logout`, `/profile`, `/expenses/*`) marked "coming in Step N" that students will implement.
- **`database/db.py`** — not yet implemented (Step 1 of the student project). Will expose `get_db()`, `init_db()`, and `seed_db()` using SQLite with `row_factory` and foreign keys enabled.
- **`templates/base.html`** — shared layout: sticky navbar, `<main>`, footer with Terms/Privacy links. All pages extend this via `{% extends "base.html" %}`.
- **`static/css/style.css`** — global design system. Uses CSS custom properties (`--ink`, `--accent`, `--paper`, `--font-display`, etc.). Do not add page-specific styles here.
- **`static/css/landing.css`** — hero and video-modal styles for the landing page only. Loaded via `{% block head %}` in `landing.html`.
- **`static/js/main.js`** — vanilla JS only (no framework). Currently wires the "See how it works" video modal on the landing page.

### Template conventions

- All pages extend `base.html` and fill `{% block title %}`, `{% block content %}`, and optionally `{% block head %}` (for page-specific CSS) and `{% block scripts %}`.
- Use `{{ url_for('route_name') }}` for all internal links — never hardcode paths.
- Auth forms POST to their own route URL and expect an `{{ error }}` variable for inline error display.

### CSS conventions

- Design tokens are defined in `:root` in `style.css` — always use variables, not raw hex values.
- Page-specific styles go in a dedicated CSS file (e.g. `landing.css`) loaded via `{% block head %}`, not in `style.css`.
- Legal pages (`/terms`, `/privacy`) share `.legal-hero` / `.legal-body` classes defined at the bottom of `style.css`.
