from app.extensions import db as _db
from app.models import Driver, Trip, Truck


def test_trips_board(auth_client):
    resp = auth_client.get("/trips/")
    assert resp.status_code == 200
    assert b"Trips Board" in resp.data


def test_trip_status_update_htmx(auth_client, app):
    with app.app_context():
        truck = Truck(plate="KHI-0001", capacity_tons=20, status="on_trip")
        driver = Driver(name="Test Driver", license_no="DL-TEST-1", status="busy")
        _db.session.add_all([truck, driver])
        _db.session.flush()

        trip = Trip(
            code="T-0001",
            origin="Karachi",
            destination="Lahore",
            status="pending",
            revenue=100000,
            truck_id=truck.id,
            driver_id=driver.id,
        )
        _db.session.add(trip)
        _db.session.commit()
        trip_id = trip.id

    resp = auth_client.post(
        "/trips/status",
        data={"trip_id": trip_id, "status": "assigned"},
    )
    assert resp.status_code == 200

    with app.app_context():
        updated = _db.session.get(Trip, trip_id)
        assert updated.status == "assigned"
