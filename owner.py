import os
import json
import csv
import io
import hmac

from datetime import datetime, timedelta, timezone
from collections import Counter

from flask import (
    Blueprint, render_template, request,
    redirect, url_for, session, jsonify, Response
)

from functools import wraps


def create_owner_blueprint(Order):

    owner = Blueprint("owner", __name__)

    IST = timezone(timedelta(hours=5, minutes=30))

    # OWNER LOGIN PROTECTION
    def login_required(function):

        @wraps(function)
        def wrapper(*args, **kwargs):

            if not session.get("owner_logged_in"):
                return redirect(url_for("owner.login"))

            return function(*args, **kwargs)

        return wrapper

    # LOGIN PAGE
    @owner.route("/login", methods=["GET", "POST"])
    def login():

        error = None

        if request.method == "POST":

            username = request.form.get("username", "")
            password = request.form.get("password", "")

            owner_password = os.environ.get("OWNER_PASSWORD")

            if (
                owner_password
                and username == "owner"
                and hmac.compare_digest(
                    password.encode(),
                    owner_password.encode()
                )
            ):

                session.clear()
                session["owner_logged_in"] = True

                return redirect(url_for("owner.dashboard"))

            error = "Invalid username or password"

        return render_template("login.html", error=error)

    # LOGOUT
    @owner.route("/logout", methods=["POST"])
    def logout():

        session.clear()

        return redirect(url_for("owner.login"))

    # OWNER DASHBOARD
    @owner.route("/owner")
    @login_required
    def dashboard():

        return render_template("owner.html")

    # FILTER PAID ORDERS
    def get_paid_orders(period):

        today = datetime.now(IST).replace(
            hour=0, minute=0, second=0, microsecond=0
        )

        if period == "week":

            start = today - timedelta(days=6)

        elif period == "month":

            start = today.replace(day=1)

        else:

            start = today

        end = today + timedelta(days=1)

        start_utc = start.astimezone(
            timezone.utc
        ).replace(tzinfo=None)

        end_utc = end.astimezone(
            timezone.utc
        ).replace(tzinfo=None)

        return Order.query.filter(
            Order.payment_status.in_(
                ["Paid - Cash", "Paid - UPI"]
            ),
            Order.created_at >= start_utc,
            Order.created_at < end_utc
        ).order_by(Order.id.desc()).all()

    # SALES ANALYTICS API
    @owner.route("/api/sales")
    @login_required
    def sales():

        period = request.args.get("period", "today")

        orders = get_paid_orders(period)

        revenue = 0
        cash = 0
        upi = 0
        beverages = 0
        regular = 0
        parcel = 0

        products = Counter()
        hourly = {hour: 0 for hour in range(24)}
        daily = Counter()

        for order in orders:

            revenue += order.total

            if order.payment_status == "Paid - Cash":
                cash += order.total

            elif order.payment_status == "Paid - UPI":
                upi += order.total

            if order.order_type == "Parcel":
                parcel += 1
            else:
                regular += 1

            for item in json.loads(order.items):

                quantity = item["quantity"]

                beverages += quantity

                products[item["name"]] += quantity

            local_time = order.created_at.replace(
                tzinfo=timezone.utc
            ).astimezone(IST)

            hourly[local_time.hour] += order.total

            daily[local_time.strftime("%Y-%m-%d")] += order.total

        total_orders = len(orders)

        average = (
            round(revenue / total_orders, 2)
            if total_orders else 0
        )

        return jsonify({

            "revenue": revenue,
            "cash": cash,
            "upi": upi,
            "total_orders": total_orders,
            "beverages": beverages,
            "regular": regular,
            "parcel": parcel,
            "average": average,

            "products": [
                {"name": name, "quantity": quantity}
                for name, quantity in products.most_common()
            ],

            "hourly": [
                {"hour": hour, "revenue": amount}
                for hour, amount in hourly.items()
            ],

            "daily": [
                {"date": date, "revenue": amount}
                for date, amount in sorted(daily.items())
            ]

        })

    # DOWNLOAD SALES REPORT
    @owner.route("/api/sales/export")
    @login_required
    def export_sales():

        period = request.args.get("period", "today")

        orders = get_paid_orders(period)

        output = io.StringIO()

        writer = csv.writer(output)

        writer.writerow([
            "Token",
            "Order Date (IST)",
            "Items",
            "Order Type",
            "Payment",
            "Status",
            "Total"
        ])

        for order in orders:

            items = json.loads(order.items)

            description = ", ".join(
                f"{item['name']} x {item['quantity']}"
                for item in items
            )

            local_time = order.created_at.replace(
                tzinfo=timezone.utc
            ).astimezone(IST)

            writer.writerow([
                order.id,
                local_time.strftime("%Y-%m-%d %H:%M:%S"),
                description,
                order.order_type,
                order.payment_status,
                order.status,
                order.total
            ])

        return Response(
            output.getvalue(),
            mimetype="text/csv",
            headers={
                "Content-Disposition":
                    "attachment; filename=teatime_sales.csv"
            }
        )

    return owner