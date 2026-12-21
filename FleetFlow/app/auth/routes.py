from flask import flash, redirect, render_template, request, url_for
from flask_login import current_user, login_user, logout_user

from app.models import User

from . import auth_bp
from .forms import LoginForm


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("fleet.dashboard"))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data.strip()).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            flash(f"Welcome, {user.username}!", "success")
            next_page = request.args.get("next") or url_for("fleet.dashboard")
            if not next_page.startswith("/") or next_page.startswith("//"):
                next_page = url_for("fleet.dashboard")
            return redirect(next_page)
        flash("Invalid username ya password.", "error")

    return render_template("auth/login.html", form=form)


@auth_bp.get("/logout")
def logout():
    logout_user()
    flash("Logged out.", "success")
    return redirect(url_for("auth.login"))
