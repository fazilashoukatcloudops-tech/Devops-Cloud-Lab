from flask import render_template
from . import fleet_bp


@fleet_bp.get("/")
def dashboard():
    return render_template("fleet/dashboard.html")


@fleet_bp.get("/trucks")
def trucks():
    return "Trucks list — coming soon"


@fleet_bp.get("/drivers")
def drivers():
    return "Drivers list — coming soon"
