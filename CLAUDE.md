# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Flask-based web application that displays course information. The application uses a simple MVC-style architecture with Flask handling routing, view functions rendering templates, and a Course model holding course data.

## Development Environment

### Setup

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Unix/Mac
python -m venv venv
source venv/bin/activate

# Install dependencies
uv pip install -r requirements.txt
```

### Running the Application

```bash
python src/app.py
```

The application will be available at `http://127.0.0.1:5000`

### Running Tests

Run from the repo root:

```bash
# Run all tests
python -m unittest discover -s tests

# Run a specific test file
python -m unittest tests.test_app

# Run a specific test case
python -m unittest tests.test_app.AppTestCase.test_index
```

If `python` is not on PATH, prefix these commands with `uv run --no-project --with-requirements requirements.txt`.

## Architecture

### Application Structure

- **src/app.py**: Application entry point. Creates the Flask app and registers routes.
- **src/views.py**: View functions that return rendered templates.
- **src/models.py**: The `Course` class and the in-memory `courses` list.
- **src/templates/**: Jinja2 HTML templates, with `layout.html` as the base.
- **src/static/css/**: CSS stylesheets.

`src/` is not a package. Modules import each other by bare name (`from views import ...`), so `src/` must be on `sys.path`. Running `src/app.py` does this implicitly, and `tests/test_app.py` does it manually.

### Key Design Patterns

1. **Separation of concerns**: Routes (app.py), view logic (views.py), and data (models.py) are in distinct modules.
2. **Manual route registration**: Routes are registered with `add_url_rule()` instead of `@app.route()` decorators, so views don't need to import the app. The `endpoint` name is what templates pass to `url_for()`.
3. **Template inheritance**: New templates should use `{% extends 'layout.html' %}` and the `title`/`content` blocks. `index.html` doesn't do this yet (see Known Issues).

### Data Model

- Course data is hardcoded in the `courses` list in models.py; there is no database or persistence layer
- `Course` has `title`, `description`, `instructor`, and `duration`, with no ID field; URL IDs are 1-based positions in the list, so reordering it changes URLs. Unknown IDs return 404
- To add new courses, modify the `courses` list. Detail pages work immediately, but the homepage links in `index.html` are hardcoded

## Known Issues

- `Course` defines no `topics`, so the Topics section in `course.html` never renders
- `index.html` hardcodes its course links and uses `{% include 'layout.html' %}` inside a full HTML document, producing nested pages

Remove an issue from this list when you fix it.

## Important Notes

- The README lists a `.env` file, but it is gitignored, not included in the repo, and not explicitly loaded by any code
- Virtual environments (`venv/`, `.venv`) should not be committed to version control

## Development Workflow

### Add Unit Tests

- Whenever you make any changes, add unit tests, run them, and make sure they pass.

### Verify Changes with Playwright (MANDATORY)

**After implementing any new feature, you MUST:**

1. Start the Flask application (if not already running - `python src/app.py`)
2. Use the Playwright MCP tool to connect to the application at `http://127.0.0.1:5000`
3. Navigate to and interact with the new feature to verify it works correctly
4. Take a screenshot of the working feature
5. Save the screenshot in the `test-output/` folder with a descriptive filename (e.g., `feature-name-verification-YYYY-MM-DD.png`)

This step ensures that all features are visually verified and provides documentation of the working state of the application.
