from . import fleet_bp


@fleet_bp.get("/")
def dashboard():
    return "FleetFlow Dashboard — coming soon"


@fleet_bp.get("/trucks")
def trucks():
    return "Trucks list — coming soon"


@fleet_bp.get("/drivers")
def drivers():
    return "Drivers list — coming soon"
