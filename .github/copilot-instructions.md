# Copilot Instructions for BillionDollar Codebase

## Big Picture Architecture
- This is a Python web application with a clear separation of concerns:
  - `app.py`: Main entry point, likely a Flask or similar web server.
  - `services/`: Contains business logic modules (e.g., `mba.py`, `personalization.py`, `reverse_bid.py`).
  - `db.py` and `easyship.db`: Database access and storage (likely SQLite).
  - `data/`: Static data files (e.g., `products.json`).
  - `static/` and `templates/`: Frontend assets and HTML templates for rendering views.

## Developer Workflows
- **Run the app:**
  - Use `python app.py` to start the web server.
- **Seed the database:**
  - Run `python scripts/seed_data.py` to populate initial data.
- **Dependencies:**
  - Install with `pip install -r requirements.txt`.
- **Debugging:**
  - Debug by modifying `app.py` and service modules; templates and static files update live.

## Project-Specific Conventions
- **Service Layer:**
  - All business logic is in `services/` modules. Each module encapsulates a distinct domain (e.g., MBA, personalization, reverse bidding).
- **Database Access:**
  - Use `db.py` for all direct database interactions. Avoid raw SQL in other files.
- **Frontend Integration:**
  - Use Jinja2 templates in `templates/` for HTML rendering. Static assets are referenced via `/static/` paths.
- **Data Files:**
  - Use `data/products.json` for product-related data. Scripts in `scripts/` may update or seed this data.

## Integration Points
- **Database:**
  - SQLite database at `easyship.db` accessed via `db.py`.
- **Business Logic:**
  - Service modules in `services/` are imported and used by `app.py`.
- **Frontend:**
  - HTML templates in `templates/` and assets in `static/` are served by the web server.

## Patterns and Examples
- **Adding a new service:**
  - Create a new module in `services/`, then import and use it in `app.py`.
- **Updating the database schema:**
  - Modify `db.py` and update `scripts/seed_data.py` as needed.
- **Customizing UI:**
  - Edit templates in `templates/` and styles in `static/css/style.css`.

## Key Files & Directories
- `app.py`: Main application logic and routing
- `db.py`: Database access layer
- `services/`: Business logic modules
- `templates/`: Jinja2 HTML templates
- `static/`: CSS, JS, and images
- `data/products.json`: Product data
- `scripts/seed_data.py`: Data seeding script

---

**Feedback Requested:**
If any section is unclear or missing important details, please specify so it can be improved for future AI agents.
