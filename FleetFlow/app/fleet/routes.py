from datetime import date, timedelta

from flask import flash, redirect, render_template, request, url_for
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models import Driver, Expense, Trip, Truck

from . import fleet_bp
from .forms import DriverForm, TruckForm


@fleet_bp.get("/")
def dashboard():
    active_trucks = Truck.query.filter(Truck.status != "maintenance").count()
    trips_today = Trip.query.filter(func.date(Trip.created_at) == date.today()).count()

    delivered = Trip.query.filter_by(status="delivered").count()
    total_finished = Trip.query.filter(Trip.status.in_(["delivered", "in_transit"])).count()
    on_time_pct = int((delivered / total_finished) * 100) if total_finished else 0

    month_start = date.today().replace(day=1)
    total_cost = db.session.query(func.coalesce(func.sum(Expense.amount), 0)) \
        .filter(Expense.expense_date >= month_start).scalar()

    kpis = [
        {"label": "Active trucks",    "value": str(active_trucks),       "change": "+3 adj", "positive": True},
        {"label": "Trips today",      "value": str(trips_today),         "change": "+12%",   "positive": True},
        {"label": "On-time delivery", "value": f"{on_time_pct}%",        "change": "-1.5%",  "positive": False},
        {"label": "Cost this month",  "value": f"Rs {total_cost/1000:.1f}K", "change": "+6%", "positive": True},
    ]

    hero_trip = Trip.query.filter_by(status="in_transit").order_by(Trip.id.desc()).first()
    if hero_trip:
        hero = {
            "code": hero_trip.container_code or "—",
            "route": f"{hero_trip.origin} to {hero_trip.destination}",
            "status": "In transit",
        }
    else:
        hero = {"code": "—", "route": "No active container", "status": "Pending"}

    labels, data = [], []
    today = date.today()
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        labels.append(d.strftime("%a"))
        data.append(Trip.query.filter(func.date(Trip.created_at) == d).count())
    weekly_trips = {"labels": labels, "data": data}

    recent = Trip.query.order_by(Trip.id.desc()).limit(3).all()
    recent_trips = [{
        "code": t.code,
        "route": f"{t.origin} - {t.destination}",
        "truck": t.truck.plate if t.truck else "—",
        "driver": t.driver.name if t.driver else "Not assigned",
        "status": t.status,
    } for t in recent]

    return render_template(
        "fleet/dashboard.html",
        kpis=kpis, hero=hero, weekly_trips=weekly_trips, recent_trips=recent_trips,
    )


@fleet_bp.get("/trucks")
def trucks():
    q = request.args.get("q", "").strip()
    status = request.args.get("status", "").strip()

    query = Truck.query
    if q:
        query = query.filter(Truck.plate.ilike(f"%{q}%"))
    if status in ("available", "on_trip", "maintenance"):
        query = query.filter_by(status=status)

    trucks_list = query.order_by(Truck.id.desc()).all()
    return render_template("fleet/trucks.html", trucks=trucks_list, q=q, status=status)


@fleet_bp.route("/trucks/new", methods=["GET", "POST"])
def new_truck():
    form = TruckForm()
    if form.validate_on_submit():
        truck = Truck(
            plate=form.plate.data.strip().upper(),
            capacity_tons=form.capacity_tons.data,
            status=form.status.data,
        )
        db.session.add(truck)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash("Ye plate pehle se mojood hai.", "error")
            return render_template("fleet/truck_form.html", form=form)
        flash("Truck add ho gaya.", "success")
        return redirect(url_for("fleet.trucks"))
    return render_template("fleet/truck_form.html", form=form)


@fleet_bp.get("/trucks/<int:truck_id>")
def truck_detail(truck_id):
    truck = Truck.query.get_or_404(truck_id)
    current_trip = Trip.query.filter(
        Trip.truck_id == truck_id,
        Trip.status.in_(["assigned", "in_transit"]),
    ).order_by(Trip.id.desc()).first()
    return render_template("fleet/truck_detail.html", truck=truck, current_trip=current_trip)


@fleet_bp.get("/drivers")
def drivers():
    drivers_list = Driver.query.order_by(Driver.id.desc()).all()
    return render_template("fleet/drivers.html", drivers=drivers_list)


@fleet_bp.route("/drivers/new", methods=["GET", "POST"])
def new_driver():
    form = DriverForm()
    if form.validate_on_submit():
        driver = Driver(
            name=form.name.data.strip(),
            license_no=form.license_no.data.strip().upper(),
            status=form.status.data,
        )
        db.session.add(driver)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash("Ye license number pehle se mojood hai.", "error")
            return render_template("fleet/driver_form.html", form=form)
        flash("Driver add ho gaya.", "success")
        return redirect(url_for("fleet.drivers"))
    return render_template("fleet/driver_form.html", form=form)
