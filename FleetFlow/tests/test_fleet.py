from app.extensions import db as _db
from app.models import Truck


def test_trucks_list_page(auth_client):
    resp = auth_client.get("/trucks")
    assert resp.status_code == 200
    assert b"Fleet" in resp.data


def test_create_truck(auth_client, app):
    resp = auth_client.post(
        "/trucks/new",
        data={"plate": "TST-1234", "capacity_tons": 20, "status": "available"},
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"TST-1234" in resp.data

    with app.app_context():
        truck = Truck.query.filter_by(plate="TST-1234").first()
        assert truck is not None
        assert truck.capacity_tons == 20


def test_duplicate_plate_rejected(auth_client, app):
    with app.app_context():
        _db.session.add(Truck(plate="DUP-999", capacity_tons=20, status="available"))
        _db.session.commit()

    resp = auth_client.post(
        "/trucks/new",
        data={"plate": "DUP-999", "capacity_tons": 20, "status": "available"},
        follow_redirects=True,
    )
    assert b"pehle se mojood" in resp.data
