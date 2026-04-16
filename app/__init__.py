from flask import Flask, jsonify

from .config import get_config
from .extensions import cors, db, jwt
from .routes.auth import auth_bp
from .routes.expenses import expenses_bp


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(get_config())

    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": "*"}})

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(expenses_bp, url_prefix="/api/expenses")

    @app.get("/api/health")
    def health():
        return jsonify(
            {
                "ok": True,
                "service": "portfolio-flask-api",
            }
        )

    with app.app_context():
        db.create_all()

    return app
