from flask import Flask, render_template, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone

import json
import os
import secrets

from owner import create_owner_blueprint


# ==========================================
# FLASK APPLICATION
# ==========================================

app = Flask(__name__)


# ==========================================
# DATABASE CONFIGURATION
# ==========================================

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///teatime.db"

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# ==========================================
# SESSION CONFIGURATION
# ==========================================

app.secret_key = (
    os.environ.get("SECRET_KEY")
    or secrets.token_hex(32)
)

app.config["SESSION_COOKIE_HTTPONLY"] = True

app.config["SESSION_COOKIE_SAMESITE"] = "Lax"


# ==========================================
# MENU DATABASE MODEL
# ==========================================

class MenuItem(db.Model):

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    name = db.Column(
        db.String(100),
        nullable=False
    )

    price = db.Column(
        db.Integer,
        nullable=False
    )

    category = db.Column(
        db.String(50),
        nullable=False
    )


# ==========================================
# ORDER DATABASE MODEL
# ==========================================

class Order(db.Model):

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    items = db.Column(
        db.Text,
        nullable=False
    )

    total = db.Column(
        db.Integer,
        nullable=False
    )

    order_type = db.Column(
        db.String(20),
        default="Regular"
    )

    status = db.Column(
        db.String(20),
        default="Awaiting Payment"
    )

    payment_status = db.Column(
        db.String(20),
        default="Unpaid"
    )

    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc)
    )


# ==========================================
# CONVERT ORDER TO JSON
# ==========================================

def serialize_order(order):

    return {

        "token": order.id,

        "items": json.loads(order.items),

        "total": order.total,

        "order_type": order.order_type,

        "status": order.status,

        "payment_status": order.payment_status

    }


# ==========================================
# CUSTOMER HOMEPAGE
# ==========================================

@app.route("/")
def home():

    menu = MenuItem.query.all()

    return render_template(
        "index.html",
        menu=menu
    )


# ==========================================
# MENU API
# ==========================================

@app.route("/api/menu")
def get_menu():

    return jsonify([

        {
            "id": item.id,
            "name": item.name,
            "price": item.price,
            "category": item.category
        }

        for item in MenuItem.query.all()

    ])


# ==========================================
# CREATE CUSTOMER ORDER
# ==========================================

@app.route("/api/order", methods=["POST"])
def create_order():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({
            "error": "Invalid request"
        }), 400

    items = data.get("items", [])

    order_type = data.get(
        "order_type",
        "Regular"
    )

    if order_type not in ["Regular", "Parcel"]:

        return jsonify({
            "error": "Invalid order type"
        }), 400

    if not isinstance(items, list) or not items:

        return jsonify({
            "error": "Cart is empty"
        }), 400

    total = 0

    order_items = []

    seen = set()

    for item in items:

        if not isinstance(item, dict):

            return jsonify({
                "error": "Invalid item"
            }), 400

        item_id = item.get("id")

        quantity = item.get("quantity")

        if (
            type(item_id) is not int
            or type(quantity) is not int
        ):

            return jsonify({
                "error": "Invalid item data"
            }), 400

        if (
            quantity < 1
            or quantity > 99
            or item_id in seen
        ):

            return jsonify({
                "error": "Invalid quantity or duplicate item"
            }), 400

        seen.add(item_id)

        menu_item = db.session.get(
            MenuItem,
            item_id
        )

        if not menu_item:

            return jsonify({
                "error": "Menu item not found"
            }), 404

        subtotal = menu_item.price * quantity

        total += subtotal

        order_items.append({

            "name": menu_item.name,

            "quantity": quantity,

            "price": menu_item.price,

            "subtotal": subtotal

        })

    new_order = Order(

        items=json.dumps(order_items),

        total=total,

        order_type=order_type,

        status="Awaiting Payment",

        payment_status="Unpaid"

    )

    db.session.add(new_order)

    db.session.commit()

    print(
        f"New order: #{new_order.id} | Rs.{total}"
    )

    return jsonify({

        "success": True,

        "token": new_order.id,

        "total": total,

        "order_type": order_type,

        "status": new_order.status,

        "tracking_url": f"/track/{new_order.id}"

    }), 201


# ==========================================
# KITCHEN DASHBOARD
# ==========================================

@app.route("/kitchen")
def kitchen():

    return render_template("kitchen.html")


# ==========================================
# GET ACTIVE KITCHEN ORDERS
# ==========================================

@app.route("/api/orders")
def get_orders():

    orders = Order.query.filter(

        Order.payment_status.in_([
            "Paid - Cash",
            "Paid - UPI"
        ]),

        Order.status.in_([
            "Pending",
            "Preparing",
            "Ready"
        ])

    ).order_by(Order.id.asc()).all()

    return jsonify([

        serialize_order(order)

        for order in orders

    ])


# ==========================================
# UPDATE ORDER STATUS
# ==========================================

@app.route(
    "/api/order/<int:order_id>/status",
    methods=["POST"]
)
def update_order_status(order_id):

    order = db.session.get(
        Order,
        order_id
    )

    if not order:

        return jsonify({
            "error": "Order not found"
        }), 404

    if order.payment_status not in [
        "Paid - Cash",
        "Paid - UPI"
    ]:

        return jsonify({
            "error": "Payment not confirmed"
        }), 403

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({
            "error": "Invalid request"
        }), 400

    new_status = data.get("status")

    allowed = {

        "Pending": "Preparing",

        "Preparing": "Ready",

        "Ready": "Collected"

    }

    if (
        new_status is None
        or allowed.get(order.status) != new_status
    ):

        return jsonify({
            "error": "Invalid status change"
        }), 400

    order.status = new_status

    db.session.commit()

    print(
        f"Token #{order.id}: {order.status}"
    )

    return jsonify({

        "success": True,

        "status": order.status

    })


# ==========================================
# COUNTER BILLING DASHBOARD
# ==========================================

@app.route("/counter")
def counter():

    menu = MenuItem.query.all()

    return render_template(
        "counter.html",
        menu=menu
    )


# ==========================================
# GET UNPAID ORDERS
# ==========================================

@app.route("/api/unpaid-orders")
def unpaid_orders():

    orders = Order.query.filter_by(

        payment_status="Unpaid",

        status="Awaiting Payment"

    ).order_by(Order.id.asc()).all()

    return jsonify([

        serialize_order(order)

        for order in orders

    ])


# ==========================================
# CONFIRM CASH OR UPI PAYMENT
# ==========================================

@app.route(
    "/api/order/<int:order_id>/payment",
    methods=["POST"]
)
def confirm_payment(order_id):

    order = db.session.get(
        Order,
        order_id
    )

    if not order:

        return jsonify({
            "error": "Order not found"
        }), 404

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({
            "error": "Invalid request"
        }), 400

    method = data.get("method")

    if method not in ["Cash", "UPI"]:

        return jsonify({
            "error": "Invalid payment method"
        }), 400

    payment_status = "Paid - " + method

    # Prevent recording the same payment twice

    if order.payment_status == payment_status:

        return jsonify({

            "success": True,

            "token": order.id,

            "payment_status": order.payment_status

        })

    if order.payment_status != "Unpaid":

        return jsonify({
            "error": "Payment already recorded"
        }), 409

    if order.status != "Awaiting Payment":

        return jsonify({
            "error": "Invalid order status"
        }), 400

    order.payment_status = payment_status

    order.status = "Pending"

    db.session.commit()

    print(
        f"Payment confirmed: Token #{order.id}"
    )

    return jsonify({

        "success": True,

        "token": order.id,

        "payment_status": order.payment_status,

        "status": order.status

    })


# ==========================================
# COMPLETED ORDER HISTORY
# ==========================================

@app.route("/api/history")
def order_history():

    orders = Order.query.filter_by(

        status="Collected"

    ).order_by(Order.id.desc()).all()

    return jsonify([

        serialize_order(order)

        for order in orders

    ])


# ==========================================
# CUSTOMER LIVE TRACKING PAGE
# ==========================================

@app.route("/track/<int:token>")
def track_order(token):

    order = db.session.get(
        Order,
        token
    )

    if not order:

        return "Order not found", 404

    return render_template(

        "tracking.html",

        token=token

    )


# ==========================================
# CUSTOMER LIVE TRACKING API
# ==========================================

@app.route("/api/track/<int:token>")
def track_order_api(token):

    order = db.session.get(
        Order,
        token
    )

    if not order:

        return jsonify({
            "error": "Order not found"
        }), 404

    return jsonify({

        "token": order.id,

        "status": order.status

    })


# ==========================================
# PUBLIC TOKEN DISPLAY
# ==========================================

@app.route("/display")
def public_display():

    return render_template("display.html")


# ==========================================
# PUBLIC TOKEN DISPLAY API
# ==========================================

@app.route("/api/display")
def display_api():

    orders = Order.query.filter(

        Order.payment_status.in_([
            "Paid - Cash",
            "Paid - UPI"
        ]),

        Order.status.in_([
            "Pending",
            "Preparing",
            "Ready"
        ])

    ).order_by(Order.id.asc()).all()

    return jsonify([

        {

            "token": order.id,

            "status": order.status

        }

        for order in orders

    ])


# ==========================================
# PHASE 9: OWNER SALES DASHBOARD
# ==========================================

app.register_blueprint(
    create_owner_blueprint(Order)
)


# ==========================================
# INITIALIZE DATABASE
# ==========================================

with app.app_context():

    db.create_all()

    # Add default menu only if menu is empty

    if MenuItem.query.count() == 0:

        items = [

            MenuItem(
                name="Regular Tea",
                price=10,
                category="Tea"
            ),

            MenuItem(
                name="Ginger Tea",
                price=15,
                category="Tea"
            ),

            MenuItem(
                name="Masala Tea",
                price=15,
                category="Tea"
            ),

            MenuItem(
                name="Lemon Tea",
                price=15,
                category="Tea"
            ),

            MenuItem(
                name="Coffee",
                price=20,
                category="Coffee"
            ),

            MenuItem(
                name="Black Coffee",
                price=20,
                category="Coffee"
            ),

            MenuItem(
                name="Badam Milk",
                price=25,
                category="Milk"
            )

        ]

        db.session.add_all(items)

        db.session.commit()

        print("Default menu added successfully!")

    # Correct previous unpaid pending orders

    old_orders = Order.query.filter_by(

        payment_status="Unpaid",

        status="Pending"

    ).all()

    for order in old_orders:

        order.status = "Awaiting Payment"

    db.session.commit()

    print("Database connected successfully!")

    print("Owner dashboard registered successfully!")


# ==========================================
# START FLASK SERVER
# ==========================================

if __name__ == "__main__":

    print("=" * 50)

    print("TEA TIME SMART SYSTEM")

    print("=" * 50)

    print("Customer: http://127.0.0.1:5000/")

    print("Counter: http://127.0.0.1:5000/counter")

    print("Kitchen: http://127.0.0.1:5000/kitchen")

    print("Display: http://127.0.0.1:5000/display")

    print("Owner: http://127.0.0.1:5000/owner")

    print("=" * 50)

    if not os.environ.get("OWNER_PASSWORD"):

        print(
            "WARNING: OWNER_PASSWORD is not configured."
        )

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
