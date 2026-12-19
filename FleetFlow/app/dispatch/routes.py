from . import dispatch_bp


@dispatch_bp.get("/")
def board():
    return "Trips Board — coming soon"


@dispatch_bp.get("/new")
def new_trip():
    return "New Trip form — coming soon"
