from . import auth_bp


@auth_bp.get("/login")
def login():
    return "Login page — coming soon"


@auth_bp.get("/logout")
def logout():
    return "Logout — coming soon"
