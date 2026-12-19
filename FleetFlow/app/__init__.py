from flask import Flask, jsonify


def create_app():
    app = Flask(__name__)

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
