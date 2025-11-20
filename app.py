# ------- Buy Now route -------

# ------- Buy Now route -------

from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import json, os
from pathlib import Path
from db import init_db, get_conn
from services.mba import related_products
from services.personalization import personalized_sort
from services.reverse_bid import evaluate_bid
from services.budget_control import BudgetController
from services.price_personalization import personalized_category_sort, update_price_preference

app = Flask(__name__, static_url_path="/static")
app.secret_key = "easyship_secret_key"

DATA_PATH = Path("data/products.json")

# Budget controller (singleton for app)
bc = BudgetController()

# Ensure database is initialized when the app module is imported.
# This makes the app work when run with the Flask development server
# (where __name__ != '__main__') and prevents "no such table" errors.
try:
    init_db()
except Exception as e:
    # If initialization fails, print a message and continue; individual routes
    # will handle DB errors. This avoids crashing in environments where DB is
    # managed externally.
    print("Warning: init_db() failed:", e)

# ------- utilities -------
def load_products():
    with open(DATA_PATH, "r") as f:
        return json.load(f)

def get_user():
    if "user_id" not in session:
        return None
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE id=?", (session["user_id"],))
    row = cur.fetchone()
    conn.close()
    if not row:
        return None
    return {"id": row["id"], "username": row["username"], "email": row["email"]}

def user_budget_for(cat):
    if "user_id" not in session: return None
    # Read budget_ranges table (min_price, max_price) and return average as a single budget value
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT min_price, max_price FROM budget_ranges WHERE user_id=? AND category=?",
                (session["user_id"], cat))
    row = cur.fetchone()
    conn.close()
    if not row:
        return None
    try:
        return (row["min_price"] + row["max_price"]) / 2
    except Exception:
        return None

def user_last_price(cat):
    if "user_id" not in session: return None
    conn = get_conn()
    cur = conn.cursor()
    # use price_preferences table and column last_purchase_price
    cur.execute("SELECT last_purchase_price FROM price_preferences WHERE user_id=? AND category=?",
                (session["user_id"], cat))
    row = cur.fetchone()
    conn.close()
    return row["last_purchase_price"] if row else None

# ------- routes -------
@app.route("/")
def home():
    prods = load_products()
    cats = sorted(list({p["category"] for p in prods}))
    # pick first 10 per category for the home sections
    cat_map = {c: [p for p in prods if p["category"] == c][:10] for c in cats}
    return render_template("home.html", categories=cats, cat_map=cat_map, user=get_user())

@app.get("/category/<cat>")
def category(cat):
    prods = [p for p in load_products() if p["category"] == cat]
    if not prods:
        flash("No products in this category.", "info")
    # personalization: prefer system-driven price preferences when available
    budget = None
    lastp = None
    user = get_user()
    if user:
        prefs = bc.get_preferences(user['id'], cat)
        if prefs:
            budget = prefs.get('avg_spend')
            lastp = prefs.get('last_purchase_price')
        else:
            # fallback to any explicit budget or last price if set via UI
            budget = user_budget_for(cat)
            lastp = user_last_price(cat)
    else:
        # anonymous user, no personalization
        budget = None
        lastp = None
    prods = personalized_sort(prods, budget, lastp)
    # Attach price_prefs for badge display (use price_preferences table)
    if user:
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT category, last_purchase_price AS last_price FROM price_preferences WHERE user_id=?", (user["id"],))
        prefs = {r["category"]: r["last_price"] for r in cur.fetchall()}
        conn.close()
        user["price_prefs"] = prefs
    return render_template("category.html", cat=cat, products=prods, user=user)

@app.get("/product/<int:pid>")
def product(pid):
    prods = load_products()
    prod = next((p for p in prods if p["id"] == pid), None)
    if not prod:
        flash("Product not found", "danger")
        return redirect(url_for("home"))
    rel = related_products(prods, prod, k=8)
    return render_template("product.html", product=prod, related=rel, user=get_user())

@app.post("/cart/add/<int:pid>")
def cart_add(pid):
    if "user_id" not in session:
        flash("Please login to add to cart", "warning")
        return redirect(url_for("login"))
    qty = int(request.form.get("qty", "1"))
    price_override = request.form.get("price_override")
    prods = load_products()
    prod = next((p for p in prods if p["id"] == pid), None)
    if not prod:
        flash("Product not found", "danger")
        return redirect(url_for("home"))
    min_threshold = float(prod["price"]) - 200
    max_threshold = float(prod["price"])
    price = float(price_override) if price_override else float(prod["price"])
    if price < min_threshold or price > max_threshold:
        flash(f"Price must be between ₹{min_threshold} and ₹{max_threshold}", "danger")
        return redirect(url_for("product", pid=pid))
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("INSERT INTO cart (user_id, product_id, qty, price) VALUES (?,?,?,?)",
                (session["user_id"], pid, qty, price))
    conn.commit()
    conn.close()
    flash("Added to cart", "success")
    return redirect(url_for("cart"))

@app.get("/cart")
def cart():
    if "user_id" not in session:
        flash("Please login to view cart", "warning")
        return redirect(url_for("login"))
    prods = {p["id"]: p for p in load_products()}
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM cart WHERE user_id=?", (session["user_id"],))
    rows = cur.fetchall()
    conn.close()
    items = []
    total = 0
    for r in rows:
        pr = prods.get(r["product_id"])
        if pr:
            total += r["price"] * r["qty"]
            items.append({"product": pr, "qty": r["qty"], "price": r["price"]})
    return render_template("cart.html", items=items, total=round(total, 2), user=get_user())

@app.post("/cart/checkout")
def cart_checkout():
    if "user_id" not in session:
        return redirect(url_for("login"))
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM cart WHERE user_id=?", (session["user_id"],))
    rows = cur.fetchall()
    prods = {p["id"]: p for p in load_products()}
    purchased_items = []
    for r in rows:
        p = prods.get(r["product_id"])
        if not p:
            continue
        cat = p["category"]
        paid = r["price"]
        # record purchase via BudgetController which updates purchase_history and price_preferences
        try:
            bc.record_purchase(session["user_id"], cat, r["product_id"], paid)
        except Exception:
            # if budget controller fails, fall back to raw DB write into price_preferences table
            cur.execute("""
                INSERT INTO price_preferences(user_id, category, min_comfort, max_comfort, avg_spend, last_purchase_price, confidence_score)
                VALUES(?,?,?,?,?,?,?)
                ON CONFLICT(user_id,category) DO UPDATE SET last_purchase_price=excluded.last_purchase_price, updated_at=CURRENT_TIMESTAMP
            """, (session["user_id"], cat, paid, paid, paid, paid, 0.5))
        purchased_items.append({"product": p, "qty": r["qty"], "price": paid})
    # clear cart
    cur.execute("DELETE FROM cart WHERE user_id=?", (session["user_id"],))
    conn.commit()
    conn.close()
    # Show dummy purchase page
    return render_template("purchase.html", items=purchased_items, user=get_user())

@app.route("/budget", methods=["GET", "POST"])
def budget():
    if "user_id" not in session:
        return redirect(url_for("login"))
    if request.method == "POST":
        cat = request.form["category"]
        amount = float(request.form["amount"])
        # translate single amount into a min/max range (assume user comfortable at ~80%-100% of amount)
        min_price = round(amount * 0.8, 2)
        max_price = round(amount, 2)
        saved = bc.set_budget_range(session["user_id"], cat, min_price, max_price)
        if saved:
            flash("Budget saved.", "success")
        else:
            flash("Failed to save budget.", "danger")
        return redirect(url_for("budget"))

    # fetch current budgets from budget_ranges table
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT category, min_price, max_price FROM budget_ranges WHERE user_id=?", (session["user_id"],))
    rows = cur.fetchall()
    bud = {}
    for r in rows:
        try:
            bud[r["category"]] = (r["min_price"] + r["max_price"]) / 2
        except Exception:
            bud[r["category"]] = r["max_price"] if r["max_price"] else None
    # also show price_preferences last_purchase_price
    cur.execute("SELECT category, last_purchase_price FROM price_preferences WHERE user_id=?", (session["user_id"],))
    prefs = {r["category"]: r["last_purchase_price"] for r in cur.fetchall()}
    conn.close()
    user = get_user()
    user["budgets"] = bud
    user["price_prefs"] = prefs
    return render_template("budget.html", user=user)

@app.post("/api/reverse_bid")
def api_reverse_bid():
    data = request.get_json(force=True)
    pid = int(data["product_id"])
    bid = float(data["bid"])
    prods = load_products()
    prod = next((p for p in prods if p["id"] == pid), None)
    if not prod:
        return jsonify({"ok": False, "error": "Product not found"}), 404
    verdict = evaluate_bid(prod["price"], bid)
    return jsonify({"ok": True, **verdict})

@app.route("/search")
def search():
    q = request.args.get("q", "").strip().lower()
    prods = load_products()
    results = []
    if q:
        for p in prods:
            hay = f'{p["name"]} {p["brand"]} {p["category"]}'.lower()
            if q in hay:
                results.append(p)

    # Get current user and their budgets
    user = get_user()
    if user and results:
        # Get unique categories from search results
        result_cats = {p["category"] for p in results}
        
        # Get budget ranges for each category
        cat_budgets = {}
        conn = get_conn()
        cur = conn.cursor()
        
        for cat in result_cats:
            # Get the exact budget amount from budget_ranges
            cur.execute("""
                SELECT min_price, max_price 
                FROM budget_ranges 
                WHERE user_id=? AND category=?
            """, (user["id"], cat))
            row = cur.fetchone()
            if row:
                # Use max_price as the target budget (what user entered)
                cat_budgets[cat] = row["max_price"]
        
        conn.close()
        
        # Sort results by exact budget match first
        def budget_sort_key(product):
            budget = cat_budgets.get(product["category"])
            if not budget:
                return (999999, -float(product["price"]))  # No budget - sort by price descending
                
            price = float(product["price"])
            
            if price == budget:
                return (0, 0)  # Exact budget match comes first
            elif price > budget:
                # Prices above budget come next, sorted by price ascending
                return (1, price - budget)
            else:
                # Prices below budget come last, sorted by price descending
                return (2, budget - price)
                
        # Sort each category's products
        sorted_results = []
        for cat in result_cats:
            cat_products = [p for p in results if p["category"] == cat]
            # Sort this category's products
            cat_sorted = sorted(cat_products, key=budget_sort_key)
            
            # For prices below budget, reverse their order to get descending
            if cat_budgets.get(cat):
                budget = cat_budgets[cat]
                below_budget = [p for p in cat_sorted if float(p["price"]) < budget]
                above_budget = [p for p in cat_sorted if float(p["price"]) >= budget]
                if below_budget:
                    below_budget.reverse()  # Reverse to get descending order
                cat_sorted = above_budget + below_budget
                
            sorted_results.extend(cat_sorted)
        
        # Sort within each category using personalized sorting
        sorted_results = []
        for cat in result_cats:
            cat_products = [p for p in results if p["category"] == cat]
            # Sort using personalized category sort
            sorted_cat = personalized_category_sort(cat_products, user["id"], cat)
            sorted_results.extend(sorted_cat)
            
        results = sorted_results  # Replace results with sorted version
    
    return render_template("search.html", q=q, results=results, user=get_user())

# --- auth ---

# --- signup route ---
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form["username"].strip()
        email = request.form.get("email","" ).strip()
        password = request.form["password"]
        if not username or not password:
            flash("Username and Password required", "danger")
            return redirect(url_for("signup"))
        conn = get_conn()
        cur = conn.cursor()
        try:
            cur.execute("INSERT INTO users(username,email,password) VALUES (?,?,?)",
                        (username, email, password))
            conn.commit()
            flash("Signup successful. Please login.", "success")
            return redirect(url_for("login"))
        except Exception as e:
            flash(f"Signup failed: {e}", "danger")
        finally:
            conn.close()
    # Render unified auth template with signup pane active on GET
    return render_template("login.html", active="signup")

# --- buy now route ---
@app.post("/buy_now/<int:pid>")
def buy_now(pid):
    if "user_id" not in session:
        flash("Please login to buy", "warning")
        return redirect(url_for("login"))
    if request.is_json:
        data = request.get_json(force=True)
        price = float(data.get("price", 0))
        qty = int(data.get("qty", 1))
    else:
        price = float(request.form.get("price", 0))
        qty = int(request.form.get("qty", 1))
    prods = load_products()
    prod = next((p for p in prods if p["id"] == pid), None)
    if not prod:
        flash("Product not found", "danger")
        return redirect(url_for("home"))
    min_threshold = float(prod["price"]) - 200
    max_threshold = float(prod["price"])
    if price < min_threshold or price > max_threshold:
        flash(f"Price must be between ₹{min_threshold} and ₹{max_threshold}", "danger")
        return redirect(url_for("product", pid=pid))
    if price < 1 or qty < 1:
        flash("Invalid price or quantity", "danger")
        return redirect(url_for("product", pid=pid))
    conn = get_conn()
    cur = conn.cursor()
    # Clear cart for instant buy
    cur.execute("DELETE FROM cart WHERE user_id=?", (session["user_id"],))
    # Add to cart
    cur.execute("INSERT INTO cart (user_id, product_id, qty, price) VALUES (?,?,?,?)",
                (session["user_id"], pid, qty, price))
    # Update purchase history and system price preferences
    cat = prod["category"]
    try:
        bc.record_purchase(session["user_id"], cat, pid, price)
    except Exception:
        # fallback raw write
        cur.execute("""
            INSERT INTO price_preferences(user_id, category, min_comfort, max_comfort, avg_spend, last_purchase_price, confidence_score)
            VALUES(?,?,?,?,?,?,?)
            ON CONFLICT(user_id,category) DO UPDATE SET last_purchase_price=excluded.last_purchase_price, updated_at=CURRENT_TIMESTAMP
        """, (session["user_id"], cat, price, price, price, price, 0.5))
    conn.commit()
    conn.close()
    # Render dummy purchase page
    return render_template("purchase.html", product=prod, qty=qty, price=price, user=get_user())

# --- login route ---
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        row = cur.fetchone()
        conn.close()
        if row:
            session["user_id"] = row["id"]
            flash("Login successful 🎉", "success")
            return redirect(url_for("home"))
        flash("Invalid credentials", "danger")
    return render_template("login.html", active="login")

@app.get("/logout")
def logout():
    session.clear()
    flash("Logged out", "info")
    return redirect(url_for("home"))

# ------- main -------
if __name__ == "__main__":
    if not Path("easyship.db").exists():
        init_db()
    # ensure data exists
    if not DATA_PATH.exists():
        from scripts.seed_data import build_products
        DATA_PATH.parent.mkdir(exist_ok=True)
        DATA_PATH.write_text(json.dumps(build_products(), indent=2))
    app.run(debug=True)


