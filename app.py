# ==============================
# IMPORTS
# ==============================
import os
import jinja2
from functools import wraps
from flask import (
    Flask, render_template, request,
    redirect, session, url_for, flash,
    jsonify
)
from flask_mysqldb import MySQL
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from config import Config
from MySQLdb import IntegrityError


# ==============================
# APP CONFIGURATION
# ==============================
app = Flask(__name__)
app.config.from_object(Config)
app.config["SECRET_KEY"] = "your_secret_key"

# Configure multiple template folders
import jinja2
app.jinja_loader = jinja2.ChoiceLoader([
    app.jinja_loader,
    jinja2.FileSystemLoader('dashboards'),
])
 
app.secret_key = "threadx_secret_key" 

mysql = MySQL(app)


# ==============================
# ROLE DECORATOR
# ==============================
def role_required(required_role):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if "role" not in session:
                return redirect("/login")
            if session["role"] != required_role:
                return redirect("/")
            return f(*args, **kwargs)
        return wrapper
    return decorator


# ==============================
# AUTH ROUTES
# ==============================
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        hashed_password = generate_password_hash(password)

        cur = mysql.connection.cursor()
        cur.execute(
            "INSERT INTO users (name, email, password_hash, role) VALUES (%s,%s,%s,%s)",
            (name, email, hashed_password, "customer")
        )
        new_user_id = cur.lastrowid
        cur.execute("INSERT INTO user_tokens (user_id, total_tokens) VALUES (%s, 0)", (new_user_id,))
        mysql.connection.commit()
        cur.close()

        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET","POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        cur = mysql.connection.cursor()

        cur.execute("SELECT id, name, password_hash, role FROM users WHERE email=%s",(email,))
        user = cur.fetchone()

        cur.close()

        if user and check_password_hash(user[2], password):

            session["user_id"] = user[0]
            session["name"] = user[1]
            session["role"] = user[3]

            # ROLE BASED REDIRECT
            if user[3] == "admin":
                return redirect("/admin/dashboard")

            elif user[3] == "warehouse":
                return redirect("/warehouse/dashboard")

            elif user[3] == "delivery":
                return redirect("/delivery/dashboard")

            else:
                return redirect("/")

        else:
            return "Invalid email or password"

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# ==============================
# ADMIN ROUTES
# ==============================
@app.route("/admin/dashboard")
@role_required("admin")
def admin_dashboard():

    cur = mysql.connection.cursor()

    cur.execute("SELECT COUNT(*) FROM users")
    total_users = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM orders")
    total_orders = cur.fetchone()[0]

    cur.execute("SELECT IFNULL(SUM(total_amount),0) FROM orders WHERE status='delivered'")
    total_revenue = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM products")
    total_products = cur.fetchone()[0]

    cur.close()

    return render_template(
        "admin.html",
        total_users=total_users,
        total_orders=total_orders,
        total_revenue=total_revenue,
        total_products=total_products
    )


@app.route("/admin/add-product", methods=["GET", "POST"])
@role_required("admin")
def add_product():

    if request.method == "POST":
        name = request.form["name"]
        description = request.form["description"]
        price = request.form["price"]
        stock = request.form["stock"]

        image = request.files["image"]
        filename = secure_filename(image.filename)
        image.save(os.path.join("static/images", filename))

        cur = mysql.connection.cursor()
        cur.execute(
            """INSERT INTO products 
               (name, description, price, stock_quantity, image_main)
               VALUES (%s,%s,%s,%s,%s)""",
            (name, description, price, stock, filename)
        )
        mysql.connection.commit()
        cur.close()

        return redirect("/admin/dashboard")

    return render_template("add-product.html")


@app.route("/admin/create-staff", methods=["GET", "POST"])
@role_required("admin")
def create_staff():

    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]
        role = request.form["role"]

        if role not in ["warehouse", "delivery"]:
            flash("Invalid role selected!")
            return redirect("/admin/create-staff")

        hashed_password = generate_password_hash(password)

        cur = mysql.connection.cursor()

        try:
            cur.execute(
                "INSERT INTO users (name, email, password_hash, role) VALUES (%s,%s,%s,%s)",
                (name, email, hashed_password, role)
            )
            mysql.connection.commit()
            flash("Staff account created successfully!")
        except IntegrityError:
            flash("Email already exists!")
        finally:
            cur.close()

        return redirect("/admin/create-staff")

    return render_template("create-staff.html")


# ==============================
# WAREHOUSE ROUTES
# ==============================
@app.route("/warehouse/dashboard")
@role_required("warehouse")
def warehouse_dashboard():

    cur = mysql.connection.cursor()

    cur.execute("""
        SELECT o.id, o.user_id, o.total_amount, o.status,
               d.id AS donation_id, d.status AS donation_status
        FROM orders o
        LEFT JOIN donations d ON o.id = d.order_id
        WHERE o.status IN ('pending','packed') OR (o.status = 'delivered' AND d.status = 'graded')
    """)

    orders = cur.fetchall()
    cur.close()

    return render_template("warehouse.html", orders=orders)


@app.route("/warehouse/pack/<int:order_id>")
@role_required("warehouse")
def mark_packed(order_id):

    cur = mysql.connection.cursor()
    cur.execute("UPDATE orders SET status='packed' WHERE id=%s", (order_id,))
    mysql.connection.commit()
    cur.close()

    return redirect("/warehouse/dashboard")


@app.route("/warehouse/receive-donation/<int:donation_id>")
@role_required("warehouse")
def confirm_donation_received(donation_id):
    cur = mysql.connection.cursor()
    cur.execute("UPDATE donations SET status='received_at_warehouse' WHERE id=%s", (donation_id,))
    mysql.connection.commit()
    cur.close()

    return redirect("/warehouse/dashboard")


# ==============================
# DELIVERY ROUTES
# ==============================
@app.route("/delivery/dashboard")
@role_required("delivery")
def delivery_dashboard():
    cur = mysql.connection.cursor()

    cur.execute("""
        SELECT o.id, o.user_id, o.total_amount,
               d.id, d.status
        FROM orders o
        JOIN donations d ON o.id = d.order_id
        WHERE o.status='packed'
    """)

    deliveries = cur.fetchall()
    cur.close()

    return render_template("delivery.html", deliveries=deliveries)


# ==============================
# PUBLIC ROUTES
# ==============================
@app.route("/")
def home():
    # Fetch latest 3 products for dynamic New Arrivals
    cur = mysql.connection.cursor()
    cur.execute("SELECT id, name, price, image_main FROM products ORDER BY id DESC LIMIT 3")
    new_arrivals = cur.fetchall()
    cur.close()

    return render_template("home.html", new_arrivals=new_arrivals)


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/shop")
def shop():

    search = request.args.get("search", "")
    min_price = request.args.get("min_price")
    max_price = request.args.get("max_price")

    query = "SELECT id, name, price, image_main FROM products WHERE 1=1"
    params = []

    if search:
        query += " AND name LIKE %s"
        params.append(f"%{search}%")

    if min_price:
        query += " AND price >= %s"
        params.append(min_price)

    if max_price:
        query += " AND price <= %s"
        params.append(max_price)

    cur = mysql.connection.cursor()
    cur.execute(query, tuple(params))
    products = cur.fetchall()
    cur.close()

    return render_template("shop.html", products=products)


@app.route("/product/<int:product_id>")
def product_detail(product_id):

    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM products WHERE id=%s", (product_id,))
    product = cur.fetchone()
    cur.close()

    return render_template("product.html", product=product)


# ==============================
# CART ROUTES
# ==============================
@app.route("/add-to-cart/<int:product_id>")
def add_to_cart(product_id):

    if "cart" not in session:
        session["cart"] = {}

    cart = session["cart"]
    product_id = str(product_id)

    cart[product_id] = cart.get(product_id, 0) + 1

    session["cart"] = cart
    session.modified = True

    return redirect("/cart")


@app.route("/cart")
def cart():

    cart_items = []
    total_price = 0

    if "cart" in session:
        cart = session["cart"]
        cur = mysql.connection.cursor()

        for product_id, quantity in cart.items():
            cur.execute(
                "SELECT id, name, price, image_main FROM products WHERE id=%s",
                (product_id,)
            )
            product = cur.fetchone()

            if product:
                item_total = product[2] * quantity
                total_price += item_total

                cart_items.append({
                    "id": product[0],
                    "name": product[1],
                    "price": product[2],
                    "image": product[3],
                    "quantity": quantity,
                    "item_total": item_total
                })

        cur.close()

    return render_template("cart.html", cart_items=cart_items, total_price=total_price)


# ==============================
# ORDER ROUTES
# ==============================
@app.route("/buy-now/<int:product_id>")
@role_required("customer")
def buy_now(product_id):

    cur = mysql.connection.cursor()
    cur.execute("SELECT price FROM products WHERE id=%s", (product_id,))
    product = cur.fetchone()

    if not product:
        return "Product not found"

    cur.execute(
        "INSERT INTO orders (user_id, total_amount, status) VALUES (%s,%s,%s)",
        (session["user_id"], product[0], "pending")
    )
    mysql.connection.commit()
    cur.close()

    return redirect("/")

print("Checkout POST triggered")

@app.route("/checkout/<int:product_id>", methods=["GET", "POST"])
@role_required("customer")
def checkout(product_id):

    cur = mysql.connection.cursor()
    cur.execute("SELECT id, name, price FROM products WHERE id=%s", (product_id,))
    product = cur.fetchone()

    if request.method == "POST":
        donate = request.form.get("donate")

        cur.execute(
            "INSERT INTO orders (user_id, total_amount, status) VALUES (%s,%s,%s)",
            (session["user_id"], product[2], "pending")
        )
        mysql.connection.commit()

        order_id = cur.lastrowid

        if donate:
            cur.execute(
                "INSERT INTO donations (user_id, order_id, status) VALUES (%s,%s,%s)",
                (session["user_id"], order_id, "requested")
            )
            mysql.connection.commit()

        cur.close()
        return redirect("/")

    return render_template("checkout.html", product=product)

# ================= new
@app.route("/delivery/grade/<int:donation_id>", methods=["POST"])
@role_required("delivery")
def grade_donation(donation_id):

    weight = float(request.form["weight"])
    grade = request.form["grade"]

    # Token rules
    token_map = {
        "A": 100,
        "B": 60,
        "C": 30
    }

    tokens = int(weight * token_map[grade])

    cur = mysql.connection.cursor()

    # Update donation
    cur.execute("""
        UPDATE donations
        SET weight_kg=%s, grade=%s, tokens_awarded=%s, status='graded'
        WHERE id=%s
    """, (weight, grade, tokens, donation_id))

    # Get user_id
    cur.execute("SELECT user_id FROM donations WHERE id=%s", (donation_id,))
    user_id = cur.fetchone()[0]

    # Check if user_tokens row exists
    cur.execute("SELECT id FROM user_tokens WHERE user_id=%s", (user_id,))
    exists = cur.fetchone()

    if exists:
        cur.execute("""
            UPDATE user_tokens
            SET total_tokens = total_tokens + %s
            WHERE user_id=%s
        """, (tokens, user_id))
    else:
        cur.execute("""
            INSERT INTO user_tokens (user_id, total_tokens)
            VALUES (%s, %s)
        """, (user_id, tokens))

    # Sustainability calculation
    water_saved = weight * 2700
    co2_saved = weight * 3.6

    cur.execute("""
        UPDATE sustainability_stats
        SET total_clothes_kg = total_clothes_kg + %s,
            water_saved_liters = water_saved_liters + %s,
            co2_saved_kg = co2_saved_kg + %s
        WHERE id=1
    """, (weight, water_saved, co2_saved))

    mysql.connection.commit()
    cur.close()

    return redirect("/delivery/dashboard")

@app.route("/customer/dashboard")
@role_required("customer")
def customer_dashboard():
    cur = mysql.connection.cursor()

    # Fetch tokens
    cur.execute("SELECT total_tokens FROM user_tokens WHERE user_id=%s", (session["user_id"],))
    token_data = cur.fetchone()
    tokens = token_data[0] if token_data else 0

    # Fetch donation history
    cur.execute("""
        SELECT weight_kg, grade, tokens_awarded, status
        FROM donations
        WHERE user_id=%s
        ORDER BY created_at DESC
    """, (session["user_id"],))

    donations = cur.fetchall()

    # Fetch order history
    cur.execute("""
        SELECT id, total_amount, status
        FROM orders
        WHERE user_id=%s
        ORDER BY created_at DESC
    """, (session["user_id"],))
    orders = cur.fetchall()

    cur.close()

    return render_template("customer-dashboard.html", tokens=tokens, donations=donations, orders=orders)

@app.route("/admin/sustainability")
@role_required("admin")
def sustainability_dashboard():
    cur = mysql.connection.cursor()

    cur.execute("SELECT total_clothes_kg, water_saved_liters, co2_saved_kg FROM sustainability_stats WHERE id=1")
    stats = cur.fetchone()

    cur.execute("SELECT SUM(tokens_awarded) FROM donations")
    total_tokens = cur.fetchone()[0] or 0

    cur.execute("SELECT COUNT(*) FROM donations WHERE status='graded'")
    total_donations = cur.fetchone()[0]

    cur.close()

    return render_template(
        "sustainability-dashboard.html",
        stats=stats,
        total_tokens=total_tokens,
        total_donations=total_donations
    )

@app.route("/delivery/delivered/<int:order_id>")
@role_required("delivery")
def mark_delivered(order_id):
    cur = mysql.connection.cursor()
    cur.execute("UPDATE orders SET status='delivered' WHERE id=%s", (order_id,))
    mysql.connection.commit()
    cur.close()

    return redirect("/delivery/dashboard")

@app.route("/subscribe", methods=["POST"])
def subscribe():

    name = request.form["name"]
    email = request.form["email"]

    cur = mysql.connection.cursor()

    try:
        cur.execute(
        "INSERT INTO newsletter (name,email) VALUES (%s,%s)",
        (name,email))
        mysql.connection.commit()
    except:
        pass

    cur.close()

    return redirect("/")

# ==============================
# CHATBOT API
# ==============================
import re
import html

@app.route("/chat", methods=["POST"])
def chatbot():
    try:
        data = request.get_json()
        if not data or "message" not in data:
            return jsonify({"reply": "I didn't receive a valid message. Please try again."})
        
        user_message = data["message"].strip().lower()
        
        # Security: Sanitize input and limit length
        if len(user_message) > 200:
            return jsonify({"reply": "Your message is too long. Please keep it under 200 characters."})
        
        # Sanitize HTML
        user_message = html.escape(user_message)
        
        # Generate response based on query type
        response = generate_chatbot_response(user_message)
        
        return jsonify({"reply": response})
        
    except Exception as e:
        print(f"Chatbot error: {e}")
        return jsonify({"reply": "I'm experiencing technical difficulties. Please try again later."})

def generate_chatbot_response(message):
    """Generate chatbot response based on message content"""
    
    # Product recommendations
    if any(keyword in message for keyword in ["product", "show", "available", "shop", "buy"]):
        return get_product_recommendations()
    
    # Token system explanations
    elif any(keyword in message for keyword in ["token", "reward", "earn", "point"]):
        return get_token_explanation()
    
    # Threadx platform explanations
    elif any(keyword in message for keyword in ["how", "work", "threadx", "process", "return"]):
        return get_platform_explanation()
    
    # Sustainability questions
    elif any(keyword in message for keyword in ["sustainability", "environment", "waste", "fashion", "eco", "green"]):
        return get_sustainability_info()
    
    # Default response
    else:
        return get_default_response()

def get_product_recommendations():
    """Fetch product recommendations from database"""
    try:
        cur = mysql.connection.cursor()
        cur.execute("SELECT name, price, description FROM products WHERE stock_quantity > 0 LIMIT 5")
        products = cur.fetchall()
        cur.close()
        
        if not products:
            return "Currently, there are no products available. Please check back later!"
        
        response = "Here are some available products:\n\n"
        for product in products:
            name, price, description = product
            response += f" {name} - ₹{price}\n{description}\n\n"
        
        response += "Would you like more details about any of these products?"
        return response
        
    except Exception as e:
        print(f"Database error: {e}")
        return "I'm having trouble accessing product information right now. Please try again later."

def get_token_explanation():
    """Explain the token reward system"""
    return """ How Threadx Tokens Work:

1. **Return Clothes**: When you return used garments through Threadx
2. **Quality Grading**: Our delivery agents grade condition (A, B, or C)
3. **Token Rewards**: 
   • Grade A: 50 tokens (excellent condition)
   • Grade B: 30 tokens (good condition)  
   • Grade C: 15 tokens (fair condition)
4. **Use Tokens**: Redeem for discounts on future purchases

Tokens reward your contribution to sustainable fashion! Each returned item helps reduce textile waste and promotes circular fashion.

Want to know more about the return process?"""

def get_platform_explanation():
    """Explain how Threadx works"""
    return """ How Threadx Works:

1. **Purchase**: Buy sustainable clothing from our platform
2. **Use**: Enjoy your garments as usual
3. **Return**: When done, return items through Threadx
4. **Collection**: Delivery agents pick up and assess condition
5. **Processing**: Items are sorted for reuse, recycling, or donation
6. **Reward**: You earn tokens based on garment condition
7. **Circular Economy**: Usable items re-enter the market

This creates a sustainable loop where clothes get multiple lives, reducing waste and environmental impact.

Ready to join the sustainable fashion revolution?"""

def get_sustainability_info():
    """Provide sustainability information"""
    return """ Why Fashion Sustainability Matters:

**The Problem:**
• 92 million tons of textile waste produced yearly
• Only 20% of clothing is recycled globally
• Fashion industry contributes 10% of global carbon emissions

**Threadx Solution:**
• Circular fashion model extends garment life
• Reduces landfill waste by up to 80%
• Saves water and energy used in new production
• Rewards sustainable behavior with tokens

**Your Impact:**
Every item returned through Threadx helps:
 Reduce textile waste in landfills
 Lower carbon emissions  
 Save water resources
 Promote circular economy

Together, we're making fashion sustainable!"""

def get_default_response():
    """Default response for unrecognized queries"""
    return """ I'm here to help with sustainable fashion! I can assist you with:

• **Product Recommendations**: "Show me products"
• **Token System**: "How do tokens work?"  
• **Platform Info**: "How does Threadx work?"
• **Sustainability**: "Why is fashion waste harmful?"

What would you like to know more about?"""

# ==============================
# MAIN
# ==============================
if __name__ == "__main__":
    app.run(debug=True)