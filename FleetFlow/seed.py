from datetime import date, timedelta

from app import create_app
from app.extensions import db
from app.models import Driver, Expense, Trip, TripEvent, Truck, User

app = create_app()

with app.app_context():
    # Users — idempotent
    if not User.query.filter_by(username="admin").first():
        admin = User(username="admin", role="admin")
        admin.set_password("admin123")
        db.session.add(admin)
        db.session.commit()
        print("Admin user created: admin / admin123")
    else:
        print("Admin user already exists.")

    # Rest — skip if already seeded
    if Truck.query.count() > 0:
        print("Rest of DB already seeded. Skip.")
        raise SystemExit(0)

    trucks = [
        Truck(plate="KHI-4521", capacity_tons=20, status="on_trip"),
        Truck(plate="LHR-2210", capacity_tons=25, status="available"),
        Truck(plate="KHI-3307", capacity_tons=20, status="available"),
        Truck(plate="KHI-7101", capacity_tons=30, status="maintenance"),
        Truck(plate="ISB-4402", capacity_tons=20, status="on_trip"),
    ]
    db.session.add_all(trucks)
    db.session.flush()

    drivers = [
        Driver(name="Ahmed Khan", license_no="DL-AK-001", status="busy"),
        Driver(name="Bilal Raza", license_no="DL-BR-002", status="available"),
        Driver(name="Usman Ali",  license_no="DL-UA-003", status="available"),
        Driver(name="Hassan Iqbal", license_no="DL-HI-004", status="busy"),
    ]
    db.session.add_all(drivers)
    db.session.flush()

    today = date.today()
    trips = [
        Trip(code="T-1042", origin="Karachi", destination="Lahore",
             container_code="40CN", status="in_transit", revenue=450000,
             truck_id=trucks[0].id, driver_id=drivers[0].id,
             created_at=today - timedelta(days=1)),
        Trip(code="T-1041", origin="Lahore", destination="Islamabad",
             container_code="20CN", status="delivered", revenue=280000,
             truck_id=trucks[1].id, driver_id=drivers[1].id,
             created_at=today - timedelta(days=2)),
        Trip(code="T-1040", origin="Karachi", destination="Hyderabad",
             container_code="20CN", status="pending", revenue=180000,
             truck_id=trucks[2].id, driver_id=drivers[2].id,
             created_at=today),
        Trip(code="T-1039", origin="Lahore", destination="Peshawar",
             container_code="40CN", status="in_transit", revenue=380000,
             truck_id=trucks[4].id, driver_id=drivers[3].id,
             created_at=today),
        Trip(code="T-1038", origin="Quetta", destination="Karachi",
             container_code="20CN", status="delivered", revenue=320000,
             truck_id=trucks[0].id, driver_id=drivers[1].id,
             created_at=today - timedelta(days=3)),
        Trip(code="T-1037", origin="Multan", destination="Lahore",
             container_code="20CN", status="in_transit", revenue=210000,
             truck_id=trucks[4].id, driver_id=drivers[3].id,
             created_at=today - timedelta(days=4)),
    ]
    db.session.add_all(trips)
    db.session.flush()

    for trip in trips:
        db.session.add(TripEvent(trip_id=trip.id, status="pending"))
        if trip.status in ("assigned", "in_transit", "delivered"):
            db.session.add(TripEvent(trip_id=trip.id, status="assigned"))
        if trip.status in ("in_transit", "delivered"):
            db.session.add(TripEvent(trip_id=trip.id, status="in_transit"))
        if trip.status == "delivered":
            db.session.add(TripEvent(trip_id=trip.id, status="delivered"))

    expenses = [
        Expense(category="fuel",        amount=18500, truck_id=trucks[0].id, trip_id=trips[0].id, expense_date=today),
        Expense(category="toll",        amount=6200,  truck_id=trucks[1].id, trip_id=trips[1].id, expense_date=today),
        Expense(category="maintenance", amount=21000, truck_id=trucks[2].id, trip_id=None,        expense_date=today - timedelta(days=1)),
        Expense(category="fuel",        amount=32000, truck_id=trucks[4].id, trip_id=trips[3].id, expense_date=today - timedelta(days=2)),
        Expense(category="toll",        amount=4800,  truck_id=trucks[0].id, trip_id=trips[4].id, expense_date=today - timedelta(days=3)),
    ]
    db.session.add_all(expenses)
    db.session.commit()

    print(f"Seeded: {Truck.query.count()} trucks, {Driver.query.count()} drivers, "
          f"{Trip.query.count()} trips, {TripEvent.query.count()} events, "
          f"{Expense.query.count()} expenses.")
