from flask import Flask, jsonify, redirect, request, url_for
from flask_login import current_user

from app.config import Config
from app.extensions import csrf, db, login_manager, migrate


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)

    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = None

    from app import models  # noqa: F401
    from app.models import User

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    from app.auth import auth_bp
    from app.costs import costs_bp
    from app.dispatch import dispatch_bp
    from app.fleet import fleet_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(fleet_bp)
    app.register_blueprint(dispatch_bp, url_prefix="/trips")
    app.register_blueprint(costs_bp, url_prefix="/costs")

    @app.get("/health")
    def health():
        return jsonify({"status": "ok", "service": "fleetflow"})

    @app.before_request
    def require_login():
        if request.endpoint is None:
            return

        if request.endpoint == "auth.login":
            if current_user.is_authenticated:
                return redirect(url_for("fleet.dashboard"))
            return

        if request.endpoint in {"health", "static"}:
            return

        if not current_user.is_authenticated:
            return redirect(url_for("auth.login", next=request.path))

    return app
