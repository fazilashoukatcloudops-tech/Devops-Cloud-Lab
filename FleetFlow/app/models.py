from datetime import datetime, date
from app.extensions import db


class Truck(db.Model):
    __tablename__ = "trucks"

    id = db.Column(db.Integer, primary_key=True)
    plate = db.Column(db.String(20), unique=True, nullable=False)
    capacity_tons = db.Column(db.Integer, default=20)
    status = db.Column(db.String(20), default="available")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Driver(db.Model):
    __tablename__ = "drivers"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    license_no = db.Column(db.String(40), unique=True, nullable=False)
    status = db.Column(db.String(20), default="available")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Trip(db.Model):
    __tablename__ = "trips"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), unique=True, nullable=False)
    origin = db.Column(db.String(80), nullable=False)
    destination = db.Column(db.String(80), nullable=False)
    container_code = db.Column(db.String(20))
    status = db.Column(db.String(20), default="pending")
    revenue = db.Column(db.Float, default=0)
    truck_id = db.Column(db.Integer, db.ForeignKey("trucks.id"))
    driver_id = db.Column(db.Integer, db.ForeignKey("drivers.id"))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    truck = db.relationship("Truck", backref="trips")
    driver = db.relationship("Driver", backref="trips")


class TripEvent(db.Model):
    __tablename__ = "trip_events"

    id = db.Column(db.Integer, primary_key=True)
    trip_id = db.Column(db.Integer, db.ForeignKey("trips.id"), nullable=False)
    status = db.Column(db.String(20), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    trip = db.relationship("Trip", backref="events")


class Expense(db.Model):
    __tablename__ = "expenses"

    id = db.Column(db.Integer, primary_key=True)
    category = db.Column(db.String(20), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    trip_id = db.Column(db.Integer, db.ForeignKey("trips.id"), nullable=True)
    truck_id = db.Column(db.Integer, db.ForeignKey("trucks.id"), nullable=True)
    expense_date = db.Column(db.Date, default=date.today)

    trip = db.relationship("Trip", backref="expenses")
    truck = db.relationship("Truck", backref="expenses")
