Guitar City — Local Development README

Overview
--------
Guitar City is a small Flask-based e-commerce demo site that showcases categories, product listings, a wishlist, 
shopping cart, checkout flow with review, and simple admin seed data. The app uses Flask, Flask-Bootstrap for styling, 
Flask-WTF for forms, and Flask-SQLAlchemy with a SQLite database stored in the project instance folder.

Key features
------------
- Landing page with featured items and navigation (home, about, contact, categories, search, wishlist, cart)
- Category pages (including special "new" and "specials") and product detail pages
- Wishlist stored in the user session (add/remove/clear)
- Shopping cart / order flow with add-to-cart, update quantity, delete items
- Checkout form with validation and review page before completing order
- Admin blueprint with a dbseed route to populate example categories and products
- Database tables are created automatically on first app start

Prerequisites
-------------
- Python 3.8+ installed and on PATH
- Git (optional)

Windows (PowerShell) quick start
-------------------------------
Open PowerShell and run the following commands from the project root (where `run.py` lives):

1: Create and activate a virtual environment

    python -m venv venv
    Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass; .\venv\Scripts\Activate.ps1

(If you prefer Command Prompt: `venv\Scripts\activate.bat`)

2: Upgrade pip and install dependencies

    python -m pip install --upgrade pip
    pip install flask flask-bootstrap flask-sqlalchemy flask-wtf

3: Run the app

    python run.py

By default the Flask development server starts at http://127.0.0.1:5000 — open that in your browser.

Populate sample data (optional)
------------------------------
If the database is empty, populate sample categories and products by opening this URL in your browser after the app is running:

    http://127.0.0.1:5000/admin/dbseed/

This route inserts seed data into the SQLite database. Only use on a fresh database since it assumes no conflicting records.
I have included a clean database with product details only to allow basic functionality for demo purposes. 

Notes & troubleshooting
-----------------------
- The app creates the SQLite file automatically at `instance/guitar.sqlite` when first started.
- If virtualenv activation fails due to ExecutionPolicy, the `Set-ExecutionPolicy` command above applies only to the current PowerShell session.
- If you see "ModuleNotFoundError", re-run `pip install` for the missing package(s).
- To run on a different port or host, edit `run.py` or start Flask in production mode and configure host/port there (e.g. `napp.run(host='0.0.0.0', port=8000, debug=True)`).
- This demo stores payment fields in the DB in plain text for demo purposes only. Do not use this approach in production.

Development tips
----------------
- Use the browser developer tools to inspect network requests for wishlist and cart AJAX endpoints.
- Use DB Browser for SQLite (`instance/guitar.sqlite`) to inspect data and verify seed records.

Contact
-------
For help with running the project locally, paste any error output into an issue or message and include the command you ran and the full traceback.

Enjoy exploring Guitar City!
