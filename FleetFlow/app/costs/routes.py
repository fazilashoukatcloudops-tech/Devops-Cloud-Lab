import csv
import io
from datetime import date

from flask import Response, flash, redirect, render_template, url_for
from sqlalchemy import func

from app.extensions import db
from app.models import Expense, Trip, Truck

from . import costs_bp
from .forms import ExpenseForm


def _month_bounds(y, m):
    first = date(y, m, 1)
    if m == 12:
        last = date(y + 1, 1, 1)
    else:
        last = date(y, m + 1, 1)
    return first, last


@costs_bp.get("/")
def list_costs():
    today = date.today()
    month_start, month_end = _month_bounds(today.year, today.month)

    total_cost = db.session.query(func.coalesce(func.sum(Expense.amount), 0)) \
        .filter(Expense.expense_date >= month_start, Expense.expense_date < month_end).scalar()
    revenue = db.session.query(func.coalesce(func.sum(Trip.revenue), 0)) \
        .filter(func.date(Trip.created_at) >= month_start).scalar()

    margin_pct = ((revenue - total_cost) / revenue * 100) if revenue else 0

    # Cost per truck (bar chart, top 6 by cost)
    truck_rows = db.session.query(
        Truck.plate, func.coalesce(func.sum(Expense.amount), 0).label("total")
    ).outerjoin(Expense, Truck.id == Expense.truck_id) \
     .group_by(Truck.id) \
     .order_by(func.coalesce(func.sum(Expense.amount), 0).desc()) \
     .limit(6).all()
    truck_chart = {
        "labels": [r[0] for r in truck_rows],
        "data": [float(r[1]) for r in truck_rows],
    }

    # Monthly cost (last 6 months)
    months_labels, months_data = [], []
    for i in range(5, -1, -1):
        y, m = today.year, today.month - i
        while m <= 0:
            m += 12
            y -= 1
        first, last = _month_bounds(y, m)
        total = db.session.query(func.coalesce(func.sum(Expense.amount), 0)) \
            .filter(Expense.expense_date >= first, Expense.expense_date < last).scalar()
        months_labels.append(date(y, m, 1).strftime("%b"))
        months_data.append(float(total))
    monthly_chart = {"labels": months_labels, "data": months_data}

    kpis = [
        {"label": "Total cost (month)", "value": f"Rs {total_cost/1000:.1f}K", "change": "+6%",   "positive": True},
        {"label": "Revenue (month)",    "value": f"Rs {revenue/1000:.1f}K",    "change": "+8%",   "positive": True},
        {"label": "Net margin",         "value": f"{margin_pct:.0f}%",         "change": "+2.5%", "positive": True},
    ]

    expenses = Expense.query.order_by(Expense.expense_date.desc(), Expense.id.desc()).limit(10).all()

    return render_template(
        "costs/list.html",
        kpis=kpis,
        expenses=expenses,
        truck_chart=truck_chart,
        monthly_chart=monthly_chart,
    )


@costs_bp.route("/new", methods=["GET", "POST"])
def new_cost():
    form = ExpenseForm()
    form.truck_id.choices = [(0, "— none —")] + [
        (t.id, t.plate) for t in Truck.query.order_by(Truck.plate).all()
    ]
    form.trip_id.choices = [(0, "— none —")] + [
        (t.id, f"{t.code} · {t.origin}→{t.destination}")
        for t in Trip.query.order_by(Trip.id.desc()).limit(20).all()
    ]

    if form.validate_on_submit():
        expense = Expense(
            category=form.category.data,
            amount=form.amount.data,
            truck_id=form.truck_id.data if form.truck_id.data else None,
            trip_id=form.trip_id.data if form.trip_id.data else None,
            expense_date=date.today(),
        )
        db.session.add(expense)
        db.session.commit()
        flash(f"Expense Rs {expense.amount:,.0f} add ho gaya.", "success")
        return redirect(url_for("costs.list_costs"))

    return render_template("costs/new.html", form=form)


@costs_bp.get("/report")
def report():
    trips = Trip.query.order_by(Trip.id.desc()).all()
    rows = []
    total_revenue = total_cost = 0
    for t in trips:
        cost = sum(e.amount for e in t.expenses)
        margin = (t.revenue or 0) - cost
        pct = (margin / t.revenue * 100) if t.revenue else 0
        rows.append({"trip": t, "cost": cost, "margin": margin, "pct": pct})
        total_revenue += t.revenue or 0
        total_cost += cost
    total_margin = total_revenue - total_cost
    total_pct = (total_margin / total_revenue * 100) if total_revenue else 0
    return render_template(
        "costs/report.html",
        rows=rows,
        total_revenue=total_revenue,
        total_cost=total_cost,
        total_margin=total_margin,
        total_pct=total_pct,
    )


@costs_bp.get("/export.csv")
def export_csv():
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Date", "Category", "Amount", "Truck", "Trip"])
    for e in Expense.query.order_by(Expense.expense_date.desc()).all():
        writer.writerow([
            e.expense_date.isoformat() if e.expense_date else "",
            e.category,
            f"{e.amount:.0f}",
            e.truck.plate if e.truck else "",
            e.trip.code if e.trip else "",
        ])
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=fleetflow-expenses.csv"},
    )
