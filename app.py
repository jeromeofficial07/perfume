from flask import (Flask, render_template, request, redirect,
                   url_for, session, flash, jsonify)
from functools import wraps
import os, datetime, copy
from sqlalchemy import false
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "aura_perfume_secret_2024"

# ─── File Upload Config ───────────────────────────────────────────────────────
UPLOAD_FOLDER    = os.path.join("static", "uploads")
ALLOWED_EXT      = {"png", "jpg", "jpeg", "gif", "webp"}
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB max
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXT

def save_uploaded_image(file_obj, product_id):
    """Save uploaded image, return static URL or None."""
    if not file_obj or not file_obj.filename:
        return None
    if not allowed_file(file_obj.filename):
        return None
    ext      = file_obj.filename.rsplit(".", 1)[1].lower()
    filename = secure_filename(f"product_{product_id}.{ext}")
    file_obj.save(os.path.join(UPLOAD_FOLDER, filename))
    return url_for("static", filename=f"uploads/{filename}")

# ─── Admin Credentials ────────────────────────────────────────────────────────
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "aura@2024"   # Change this after first login!

# ─── Product Catalogue ────────────────────────────────────────────────────────
import json

# ─── JSON file path ───────────────────────────────────────────
PRODUCTS_FILE = "products.json"

# ─── Default products (used only on very first run) ───────────
DEFAULT_PRODUCTS = [
    {
        "id": 1, "name": "Midnight Rose", "brand": "Maison Aura",
        "price": 4999, "original_price": 6500,
        "category": "floral", "gender": "women", "size": "100ml",
        "rating": 4.8, "reviews": 128, "badge": "Bestseller", "stock": 45,
        "description": "A luxurious blend of Bulgarian rose, oud wood, and dark musk.",
        "notes": {"top": "Bulgarian Rose, Saffron", "heart": "Oud, Jasmine", "base": "Dark Musk, Amber"},
        "image": "https://images.unsplash.com/photo-1541643600914-78b084683702?w=600&q=80"
    },
    {
        "id": 2, "name": "Sahara Dusk", "brand": "Maison Aura",
        "price": 5499, "original_price": 7000,
        "category": "woody", "gender": "men", "size": "100ml",
        "rating": 4.7, "reviews": 94, "badge": "New", "stock": 30,
        "description": "Desert warmth meets cool evening air. Sandalwood, vetiver, and citrus.",
        "notes": {"top": "Bergamot, Cardamom", "heart": "Sandalwood, Vetiver", "base": "Cedarwood, White Musk"},
        "image": "https://images.unsplash.com/photo-1588405748880-12d1d2a59f75?w=600&q=80"
    },
    {
        "id": 3, "name": "Velvet Oud", "brand": "Noir Essence",
        "price": 7999, "original_price": 9500,
        "category": "oriental", "gender": "unisex", "size": "75ml",
        "rating": 4.9, "reviews": 211, "badge": "Luxury", "stock": 12,
        "description": "The king of orientals. Pure oud sourced from Assam wrapped in velvet rose.",
        "notes": {"top": "Rose, Pink Pepper", "heart": "Oud, Patchouli", "base": "Vanilla, Benzoin"},
        "image": "https://images.unsplash.com/photo-1587017539504-67cfbddac569?w=600&q=80"
    },
    {
        "id": 4, "name": "Coastal Breeze", "brand": "Aqua Viva",
        "price": 3499, "original_price": 4500,
        "category": "fresh", "gender": "unisex", "size": "100ml",
        "rating": 4.5, "reviews": 76, "badge": "", "stock": 60,
        "description": "Clean ocean air, sea salt, and driftwood. Light, effortless, unforgettable.",
        "notes": {"top": "Sea Salt, Citrus", "heart": "Aquatic Lotus, Cyclamen", "base": "Driftwood, Musk"},
        "image": "https://images.unsplash.com/photo-1523293182086-7651a899d37f?w=600&q=80"
    },
    {
        "id": 5, "name": "Golden Amber", "brand": "Noir Essence",
        "price": 6299, "original_price": 8000,
        "category": "oriental", "gender": "women", "size": "50ml",
        "rating": 4.6, "reviews": 153, "badge": "Limited", "stock": 8,
        "description": "Rich, resinous amber with ylang-ylang and creamy iris.",
        "notes": {"top": "Bergamot, Iris", "heart": "Ylang-Ylang, Heliotrope", "base": "Amber, Benzoin, Vanilla"},
        "image": "https://images.unsplash.com/photo-1615634260167-c8cdede054de?w=600&q=80"
    },
    {
        "id": 6, "name": "Noir Tobacco", "brand": "Maison Aura",
        "price": 5999, "original_price": 7200,
        "category": "woody", "gender": "men", "size": "100ml",
        "rating": 4.7, "reviews": 89, "badge": "", "stock": 22,
        "description": "Dark, smoky, and commanding. Cured tobacco leaf and leather.",
        "notes": {"top": "Black Pepper, Rum", "heart": "Tobacco Leaf, Leather", "base": "Vanilla, Oakmoss"},
        "image": "https://images.unsplash.com/photo-1590439471364-192aa70c0b53?w=600&q=80"
    },
    {
        "id": 7, "name": "Cherry Blossom", "brand": "Aqua Viva",
        "price": 3999, "original_price": 5000,
        "category": "floral", "gender": "women", "size": "100ml",
        "rating": 4.4, "reviews": 62, "badge": "Spring", "stock": 35,
        "description": "The fleeting beauty of Japanese sakura over a soft white musk base.",
        "notes": {"top": "Cherry Blossom, Peach", "heart": "Peony, Rose", "base": "White Musk, Sandalwood"},
        "image": "https://images.unsplash.com/photo-1592945403244-b3fbafd7f539?w=600&q=80"
    },
    {
        "id": 8, "name": "Cedar & Smoke", "brand": "Noir Essence",
        "price": 6799, "original_price": 8500,
        "category": "woody", "gender": "unisex", "size": "75ml",
        "rating": 4.8, "reviews": 107, "badge": "", "stock": 18,
        "description": "Campfire evenings distilled into perfume. Smoky cedarwood and vetiver.",
        "notes": {"top": "Birch, Juniper", "heart": "Cedarwood, Smoke", "base": "Vetiver, Leather"},
        "image": "https://images.unsplash.com/photo-1563170351-be82bc888aa4?w=600&q=80"
    },
]

# ─── Load / Save helpers ──────────────────────────────────────
def load_products():
    """Load products from JSON file. Create file if it doesn't exist."""
    if os.path.exists(PRODUCTS_FILE):
        with open(PRODUCTS_FILE, "r") as f:
            return json.load(f)
    # First run — save defaults and return them
    save_products(DEFAULT_PRODUCTS)
    return DEFAULT_PRODUCTS

def save_products(products):
    """Save products list to JSON file immediately."""
    with open(PRODUCTS_FILE, "w") as f:
        json.dump(products, f, indent=2, ensure_ascii=False)

def get_next_id(products):
    """Get next available product ID."""
    if not products:
        return 1
    return max(p["id"] for p in products) + 1

# ─── Load products on startup ─────────────────────────────────
PRODUCTS = load_products()

ORDERS = [
    {"id":"AURA4F2A1B","name":"Priya Sharma","email":"priya@example.com",
     "address":"12 MG Road, Bangalore","city":"Bangalore","pincode":"560001",
     "payment":"upi","total":12498,"status":"delivered",
     "date":"2024-11-01","items":[{"name":"Midnight Rose","qty":1,"price":4999},
                                   {"name":"Velvet Oud","qty":1,"price":7999}]},
    {"id":"AURA7C3D9E","name":"Arjun Mehta","email":"arjun@example.com",
     "address":"45 Anna Salai, Chennai","city":"Chennai","pincode":"600002",
     "payment":"card","total":5499,"status":"shipped",
     "date":"2024-11-03","items":[{"name":"Sahara Dusk","qty":1,"price":5499}]},
    {"id":"AURA1A8F6C","name":"Meena Iyer","email":"meena@example.com",
     "address":"7 Park Street, Kolkata","city":"Kolkata","pincode":"700016",
     "payment":"cod","total":7998,"status":"processing",
     "date":"2024-11-05","items":[{"name":"Cherry Blossom","qty":2,"price":3999}]},
    {"id":"AURA9B2E4D","name":"Rahul Nair","email":"rahul@example.com",
     "address":"3 Bandra West, Mumbai","city":"Mumbai","pincode":"400050",
     "payment":"netbanking","total":6799,"status":"pending",
     "date":"2024-11-06","items":[{"name":"Cedar & Smoke","qty":1,"price":6799}]},
    {"id":"AURA5D7A3F","name":"Lakshmi Rao","email":"lakshmi@example.com",
     "address":"22 Jubilee Hills, Hyderabad","city":"Hyderabad","pincode":"500033",
     "payment":"upi","total":6299,"status":"cancelled",
     "date":"2024-11-07","items":[{"name":"Golden Amber","qty":1,"price":6299}]},
]

CATEGORIES     = ["all", "floral", "woody", "oriental", "fresh"]
GENDERS        = ["all", "men", "women", "unisex"]
ORDER_STATUSES = ["pending", "processing", "shipped", "delivered", "cancelled"]

# ─── Helpers ──────────────────────────────────────────────────────────────────
def get_cart():
    return session.get("cart", {})

def cart_count():
    return sum(item["qty"] for item in get_cart().values())

def cart_total():
    total = 0
    for pid, item in get_cart().items():
        p = next((p for p in PRODUCTS if p["id"] == int(pid)), None)
        if p:
            total += p["price"] * item["qty"]
    return total

app.jinja_env.globals.update(cart_count=cart_count, cart_total=cart_total)

# ─── Admin Auth Decorator ─────────────────────────────────────────────────────
def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("admin_logged_in"):
            flash("Please login to access the admin panel.", "error")
            return redirect(url_for("admin_login"))
        return f(*args, **kwargs)
    return decorated

# ═══════════════════════════════════════════════════════════════════════════════
#  ADMIN ROUTES
# ═══════════════════════════════════════════════════════════════════════════════

# ── 1. Login / Logout ─────────────────────────────────────────────────────────
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if session.get("admin_logged_in"):
        return redirect(url_for("admin_dashboard"))
    if request.method == "POST":
        u = request.form.get("username", "").strip()
        p = request.form.get("password", "")
        if u == ADMIN_USERNAME and p == ADMIN_PASSWORD:
            session["admin_logged_in"] = True
            session["admin_user"] = u
            flash("Welcome back, Admin!", "success")
            return redirect(url_for("admin_dashboard"))
        flash("Invalid credentials. Try again.", "error")
    return render_template("admin/login.html")

@app.route("/admin/logout")
def admin_logout():
    session.pop("admin_logged_in", None)
    session.pop("admin_user", None)
    flash("Logged out successfully.", "info")
    return redirect(url_for("admin_login"))

# ── 2. Dashboard ──────────────────────────────────────────────────────────────
@app.route("/admin")
@app.route("/admin/dashboard")
@admin_required
def admin_dashboard():
    total_revenue  = sum(o["total"] for o in ORDERS if o["status"] != "cancelled")
    total_orders   = len(ORDERS)
    pending_orders = sum(1 for o in ORDERS if o["status"] == "pending")
    delivered      = sum(1 for o in ORDERS if o["status"] == "delivered")
    low_stock      = [p for p in PRODUCTS if p.get("stock", 0) <= 15]
    recent_orders  = sorted(ORDERS, key=lambda o: o["date"], reverse=True)[:5]
    top_products   = sorted(PRODUCTS, key=lambda p: p["reviews"], reverse=True)[:5]
    cat_revenue = {}
    for p in PRODUCTS:
        cat_revenue[p["category"]] = cat_revenue.get(p["category"], 0) + p["price"]
    return render_template("admin/dashboard.html",
        total_revenue=total_revenue, total_orders=total_orders,
        pending_orders=pending_orders, delivered=delivered,
        low_stock=low_stock, recent_orders=recent_orders,
        top_products=top_products, cat_revenue=cat_revenue,
        total_products=len(PRODUCTS))

# ── 3. Products List ──────────────────────────────────────────────────────────
@app.route("/admin/products")
@admin_required
def admin_products():
    search   = request.args.get("search", "").lower().strip()
    category = request.args.get("category", "all")
    filtered = PRODUCTS[:]
    if search:
        filtered = [p for p in filtered if search in p["name"].lower() or search in p["brand"].lower()]
    if category != "all":
        filtered = [p for p in filtered if p["category"] == category]
    return render_template("admin/products.html",
        products=filtered, categories=CATEGORIES, search=search, selected_cat=category)

# ── 4. Add Product ────────────────────────────────────────────────────────────
@app.route("/admin/products/add", methods=["GET", "POST"])
@admin_required
def admin_add_product():
    if request.method == "POST":
        name  = request.form.get("name", "").strip()
        brand = request.form.get("brand", "").strip()

        if not name or not brand:
            flash("Name and Brand are required.", "error")
            return render_template("admin/add_product.html",
                                   categories=CATEGORIES[1:], genders=GENDERS[1:])

        # Image: file upload takes priority over URL
        new_id       = get_next_id(PRODUCTS)
        uploaded_url = save_uploaded_image(request.files.get("image_file"), new_id)
        image        = uploaded_url or request.form.get("image_url", "").strip()

        try:
            price = int(request.form.get("price", 0))
        except (ValueError, TypeError):
            price = 0

        try:
            original_price = int(request.form.get("original_price", 0))
        except (ValueError, TypeError):
            original_price = 0

        try:
            stock = int(request.form.get("stock", 0))
        except (ValueError, TypeError):
            stock = 0

        try:
            rating = float(request.form.get("rating", 4.5))
            rating = max(1.0, min(5.0, rating))
        except (ValueError, TypeError):
            rating = 4.5

        try:
            reviews = int(request.form.get("reviews", 0))
        except (ValueError, TypeError):
            reviews = 0

        new_product = {
            "id":             new_id,
            "name":           name,
            "brand":          brand,
            "price":          price,
            "original_price": original_price,
            "category":       request.form.get("category", "floral"),
            "gender":         request.form.get("gender", "unisex"),
            "size":           request.form.get("size", "100ml").strip(),
            "rating":         rating,
            "reviews":        reviews,
            "badge":          request.form.get("badge", "").strip(),
            "stock":          stock,
            "description":    request.form.get("description", "").strip(),
            "notes": {
                "top":   request.form.get("notes_top",   "").strip(),
                "heart": request.form.get("notes_heart", "").strip(),
                "base":  request.form.get("notes_base",  "").strip(),
            },
            "image": image,
        }

        
        PRODUCTS.append(new_product)
        save_products(PRODUCTS)           # ← save to file
        flash(f"Product '{name}' added successfully!", "success")
        return redirect(url_for("admin_products"))
    
    return render_template("admin/add_product.html",
                           categories=CATEGORIES[1:], genders=GENDERS[1:])

# ── 5. Edit Product ───────────────────────────────────────────────────────────
@app.route("/admin/products/edit/<int:pid>", methods=["GET", "POST"])
@admin_required
def admin_edit_product(pid):
    product = next((p for p in PRODUCTS if p["id"] == pid), None)
    if not product:
        flash("Product not found.", "error")
        return redirect(url_for("admin_products"))
    if request.method == "POST":
        product["name"]           = request.form.get("name", "").strip()
        product["brand"]          = request.form.get("brand", "").strip()
        product["price"]          = int(request.form.get("price", 0))
        product["original_price"] = int(request.form.get("original_price", 0))
        product["category"]       = request.form.get("category", "floral")
        product["gender"]         = request.form.get("gender", "unisex")
        product["size"]           = request.form.get("size", "100ml").strip()
        product["rating"]         = float(request.form.get("rating", 4.5))
        product["reviews"]        = int(request.form.get("reviews", 0))
        product["badge"]          = request.form.get("badge", "").strip()
        product["stock"]          = int(request.form.get("stock", 0))
        product["description"]    = request.form.get("description", "").strip()
        product["notes"]          = {
            "top":   request.form.get("notes_top", "").strip(),
            "heart": request.form.get("notes_heart", "").strip(),
            "base":  request.form.get("notes_base", "").strip(),
        }
        # Handle image: file upload takes priority over URL
        uploaded = save_uploaded_image(request.files.get("image_file"), pid)
        if uploaded:
            product["image"] = uploaded
        else:
            url = request.form.get("image_url", "").strip()
            if url:
                product["image"] = url
                save_products(PRODUCTS)
        flash(f"Product '{product['name']}' updated!", "success")
        return redirect(url_for("admin_products"))
    return render_template("admin/edit_product.html",
        product=product, categories=CATEGORIES[1:], genders=GENDERS[1:])

# ── 6. Delete Product ─────────────────────────────────────────────────────────
@app.route("/admin/products/delete/<int:pid>", methods=["POST"])
@admin_required
def admin_delete_product(pid):
    global PRODUCTS
    product = next((p for p in PRODUCTS if p["id"] == pid), None)
    if product:
        PRODUCTS = [p for p in PRODUCTS if p["id"] != pid]
        save_products(PRODUCTS) 
        flash(f"Product '{product['name']}' deleted.", "info")
    else:
        flash("Product not found.", "error")
    return redirect(url_for("admin_products"))

# ── 7. Orders List ────────────────────────────────────────────────────────────
@app.route("/admin/orders")
@admin_required
def admin_orders():
    status = request.args.get("status", "all")
    search = request.args.get("search", "").lower().strip()
    filtered = ORDERS[:]
    if status != "all":
        filtered = [o for o in filtered if o["status"] == status]
    if search:
        filtered = [o for o in filtered if search in o["id"].lower()
                    or search in o["name"].lower() or search in o["email"].lower()]
    filtered = sorted(filtered, key=lambda o: o["date"], reverse=True)
    return render_template("admin/orders.html",
        orders=filtered, statuses=ORDER_STATUSES,
        selected_status=status, search=search)

# ── 8. Order Detail ───────────────────────────────────────────────────────────
@app.route("/admin/orders/<order_id>")
@admin_required
def admin_order_detail(order_id):
    order = next((o for o in ORDERS if o["id"] == order_id), None)
    if not order:
        flash("Order not found.", "error")
        return redirect(url_for("admin_orders"))
    return render_template("admin/order_detail.html", order=order, statuses=ORDER_STATUSES)

# ── 9. Update Order Status ────────────────────────────────────────────────────
@app.route("/admin/orders/<order_id>/status", methods=["POST"])
@admin_required
def admin_update_order_status(order_id):
    order = next((o for o in ORDERS if o["id"] == order_id), None)
    if order:
        new_status = request.form.get("status")
        if new_status in ORDER_STATUSES:
            order["status"] = new_status
            flash(f"Order {order_id} status updated to '{new_status}'.", "success")
    return redirect(url_for("admin_order_detail", order_id=order_id))

# ── 10. Settings ──────────────────────────────────────────────────────────────
@app.route("/admin/settings", methods=["GET", "POST"])
@admin_required
def admin_settings():
    if request.method == "POST":
        action = request.form.get("action")
        if action == "change_password":
            current = request.form.get("current_password")
            new_pw  = request.form.get("new_password")
            confirm = request.form.get("confirm_password")
            global ADMIN_PASSWORD
            if current != ADMIN_PASSWORD:
                flash("Current password is incorrect.", "error")
            elif new_pw != confirm:
                flash("New passwords do not match.", "error")
            elif len(new_pw) < 6:
                flash("Password must be at least 6 characters.", "error")
            else:
                ADMIN_PASSWORD = new_pw
                flash("Password changed successfully!", "success")
        return redirect(url_for("admin_settings"))
    return render_template("admin/settings.html",
        username=ADMIN_USERNAME,
        total_products=len(PRODUCTS),
        total_orders=len(ORDERS))

# ── 11. Admin API: stats for chart ────────────────────────────────────────────
@app.route("/admin/api/stats")
@admin_required
def admin_api_stats():
    daily = {}
    for o in ORDERS:
        if o["status"] != "cancelled":
            daily[o["date"]] = daily.get(o["date"], 0) + o["total"]
    return jsonify({"daily_revenue": daily, "total": sum(daily.values()), "orders": len(ORDERS)})

# ═══════════════════════════════════════════════════════════════════════════════
#  PUBLIC ROUTES
# ═══════════════════════════════════════════════════════════════════════════════

@app.route("/")
def home():
    featured   = [p for p in PRODUCTS if p.get("badge") in ("Bestseller","Luxury","New")][:4]
    bestseller = next((p for p in PRODUCTS if p.get("badge") == "Bestseller"), PRODUCTS[0])
    return render_template("home.html", featured=featured, bestseller=bestseller, products=PRODUCTS)

@app.route("/shop")
def shop():
    category = request.args.get("category","all")
    gender   = request.args.get("gender","all")
    sort     = request.args.get("sort","default")
    search   = request.args.get("search","").lower().strip()
    filtered = PRODUCTS[:]
    if category != "all": filtered = [p for p in filtered if p["category"] == category]
    if gender   != "all": filtered = [p for p in filtered if p["gender"]   == gender]
    if search:            filtered = [p for p in filtered if search in p["name"].lower() or search in p["brand"].lower()]
    if sort == "price_asc":   filtered.sort(key=lambda p: p["price"])
    elif sort == "price_desc": filtered.sort(key=lambda p: p["price"], reverse=True)
    elif sort == "rating":     filtered.sort(key=lambda p: p["rating"], reverse=True)
    return render_template("shop.html", products=filtered, categories=CATEGORIES,
                           genders=GENDERS, selected_cat=category,
                           selected_gender=gender, selected_sort=sort, search=search)

@app.route("/product/<int:pid>")
def product_detail(pid):
    product = next((p for p in PRODUCTS if p["id"] == pid), None)
    if not product:
        flash("Product not found.", "error")
        return redirect(url_for("shop"))
    related = [p for p in PRODUCTS if p["category"] == product["category"] and p["id"] != pid][:3]
    return render_template("product_detail.html", product=product, related=related)

@app.route("/cart")
def cart():
    items = []
    for pid, item in get_cart().items():
        p = next((p for p in PRODUCTS if p["id"] == int(pid)), None)
        if p: items.append({**p, "qty": item["qty"], "subtotal": p["price"] * item["qty"]})
    return render_template("cart.html", items=items, total=cart_total())

@app.route("/cart/add/<int:pid>", methods=["POST"])
def add_to_cart(pid):
    qty  = int(request.form.get("qty", 1))
    cart = get_cart()
    key  = str(pid)
    cart[key] = {"qty": cart[key]["qty"] + qty} if key in cart else {"qty": qty}
    session["cart"] = cart
    flash("Added to cart!", "success")
    return redirect(request.referrer or url_for("shop"))

@app.route("/cart/update/<int:pid>", methods=["POST"])
def update_cart(pid):
    qty  = int(request.form.get("qty", 1))
    cart = get_cart()
    key  = str(pid)
    if qty <= 0: cart.pop(key, None)
    else:        cart[key] = {"qty": qty}
    session["cart"] = cart
    return redirect(url_for("cart"))

@app.route("/cart/remove/<int:pid>")
def remove_from_cart(pid):
    cart = get_cart()
    cart.pop(str(pid), None)
    session["cart"] = cart
    flash("Item removed.", "info")
    return redirect(url_for("cart"))

@app.route("/cart/clear")
def clear_cart():
    session["cart"] = {}
    return redirect(url_for("cart"))

@app.route("/checkout", methods=["GET","POST"])
def checkout():
    if request.method == "POST":
        name    = request.form.get("name")
        email   = request.form.get("email")
        address = request.form.get("address")
        city    = request.form.get("city")
        pincode = request.form.get("pincode")
        payment = request.form.get("payment")
        if not all([name, email, address, city, pincode, payment]):
            flash("Please fill in all fields.", "error")
            return redirect(url_for("checkout"))
        cart_items = []
        for pid, item in get_cart().items():
            p = next((p for p in PRODUCTS if p["id"] == int(pid)), None)
            if p: cart_items.append({"name": p["name"], "qty": item["qty"], "price": p["price"]})
        order_id  = f"AURA{os.urandom(3).hex().upper()}"
        new_order = {
            "id": order_id, "name": name, "email": email,
            "address": address, "city": city, "pincode": pincode,
            "payment": payment, "total": cart_total(), "status": "pending",
            "date": datetime.date.today().isoformat(), "items": cart_items,
        }
        ORDERS.append(new_order)
        session["last_order"] = {"id": order_id, "name": name,
                                  "email": email, "total": new_order["total"], "payment": payment}
        session["cart"] = {}
        flash(f"Order {order_id} placed!", "success")
        return redirect(url_for("order_success"))
    items = []
    for pid, item in get_cart().items():
        p = next((p for p in PRODUCTS if p["id"] == int(pid)), None)
        if p: items.append({**p, "qty": item["qty"], "subtotal": p["price"] * item["qty"]})
    return render_template("checkout.html", items=items, total=cart_total())

@app.route("/order-success")
def order_success():
    order = session.get("last_order")
    if not order: return redirect(url_for("home"))
    return render_template("order_success.html", order=order)

@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/api/search")
def api_search():
    q = request.args.get("q","").lower()
    results = [{"id":p["id"],"name":p["name"],"brand":p["brand"],"price":p["price"]}
               for p in PRODUCTS if q in p["name"].lower() or q in p["brand"].lower()] if len(q)>=2 else []
    return jsonify(results)

if __name__ == "__main__":
    app.run(debug= false)