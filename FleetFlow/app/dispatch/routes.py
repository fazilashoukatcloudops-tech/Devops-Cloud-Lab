from flask import flash, redirect, render_template, request, url_for

from app.extensions import db
from app.models import Driver, Trip, TripEvent, Truck

from . import dispatch_bp
from .forms import TripForm

VALID_STATUSES = ["pending", "assigned", "in_transit", "delivered"]


def _board_context():
    columns = {s: [] for s in VALID_STATUSES}
    for t in Trip.query.order_by(Trip.id.desc()).all():
        if t.status in columns:
            columns[t.status].append(t)
    return {"columns": columns, "statuses": VALID_STATUSES}


def _next_trip_code():
    last = Trip.query.order_by(Trip.id.desc()).first()
    if not last:
        return "T-1001"
    try:
        n = int(last.code.split("-")[1])
    except (ValueError, IndexError):
        n = 1000
    return f"T-{n + 1}"


@dispatch_bp.get("/")
def board():
    return render_template("dispatch/board.html", **_board_context())


@dispatch_bp.route("/new", methods=["GET", "POST"])
def new_trip():
    form = TripForm()
    form.truck_id.choices = [(0, "— select —")] + [
        (t.id, f"{t.plate} · {t.capacity_tons}t")
        for t in Truck.query.filter_by(status="available").order_by(Truck.plate).all()
    ]
    form.driver_id.choices = [(0, "— select —")] + [
        (d.id, d.name)
        for d in Driver.query.filter_by(status="available").order_by(Driver.name).all()
    ]

    if form.validate_on_submit():
        if not form.truck_id.data or not form.driver_id.data:
            flash("Truck aur driver dono chunna zaroori hai.", "error")
            return render_template("dispatch/new_trip.html", form=form)

        truck = Truck.query.get(form.truck_id.data)
        driver = Driver.query.get(form.driver_id.data)
        if not truck or not driver or truck.status != "available" or driver.status != "available":
            flash("Chuna hua truck ya driver ab available nahi.", "error")
            return render_template("dispatch/new_trip.html", form=form)

        trip = Trip(
            code=_next_trip_code(),
            origin=form.origin.data.strip(),
            destination=form.destination.data.strip(),
            container_code=(form.container_code.data or "").strip().upper() or None,
            revenue=form.revenue.data or 0,
            status="assigned",
            truck_id=truck.id,
            driver_id=driver.id,
        )
        truck.status = "on_trip"
        driver.status = "busy"
        db.session.add(trip)
        db.session.flush()
        db.session.add(TripEvent(trip_id=trip.id, status="assigned"))
        db.session.commit()
        flash(f"Trip {trip.code} create ho gaya.", "success")
        return redirect(url_for("dispatch.board"))

    return render_template("dispatch/new_trip.html", form=form)


@dispatch_bp.get("/<int:trip_id>")
def trip_detail(trip_id):
    trip = Trip.query.get_or_404(trip_id)
    events = TripEvent.query.filter_by(trip_id=trip.id).order_by(TripEvent.id.desc()).all()
    return render_template("dispatch/trip_detail.html", trip=trip, events=events)


@dispatch_bp.post("/status")
def set_status():
    trip_id = request.form.get("trip_id", type=int)
    new_status = request.form.get("status", "")
    trip = Trip.query.get_or_404(trip_id)

    if new_status in VALID_STATUSES and trip.status != new_status:
        trip.status = new_status
        if trip.truck_id:
            trip.truck.status = "available" if new_status in ("pending", "delivered") else "on_trip"
        if trip.driver_id:
            trip.driver.status = "available" if new_status in ("pending", "delivered") else "busy"
        db.session.add(TripEvent(trip_id=trip.id, status=new_status))
        db.session.commit()

    return render_template("dispatch/_columns.html", **_board_context())
