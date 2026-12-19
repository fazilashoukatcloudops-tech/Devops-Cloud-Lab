from flask import Flask, jsonify

from app.config import Config
from app.extensions import db, migrate, csrf


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)

    from app import models  # noqa: F401

    from app.auth import auth_bp
    from app.fleet import fleet_bp
    from app.dispatch import dispatch_bp
    from app.costs import costs_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(fleet_bp)
    app.register_blueprint(dispatch_bp, url_prefix="/trips")
    app.register_blueprint(costs_bp, url_prefix="/costs")

    @app.get("/health")
    def health():
        return jsonify({"status": "ok", "service": "fleetflow"})

    return app
