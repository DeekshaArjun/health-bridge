"""Flask application factory for HealthBridge AI."""

import uuid
from flask import Flask, g, request
from flask_cors import CORS

from app.config import Config
from app.routes.assistant import assistant_bp
from app.routes.auth import auth_bp
from app.routes.consents import consents_bp
from app.routes.feedback import feedback_bp
from app.routes.health import health_bp
from app.routes.me import me_bp
from app.routes.needs import needs_bp
from app.routes.protected import protected_bp
from app.routes.public import public_bp
from app.routes.referrals import referrals_bp
from app.utils.errors import AppError
from app.utils.responses import error_response


def create_app(config_overrides: dict | None = None) -> Flask:
    """Create and configure the Flask application instance."""
    app = Flask(__name__)
    app.config.from_object(Config)
    if config_overrides:
        app.config.update(config_overrides)

    CORS(
        app,
        resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}},
        supports_credentials=False,
    )

    @app.before_request
    def attach_request_id():
        g.request_id = request.headers.get("X-Request-Id") or str(uuid.uuid4())

    @app.after_request
    def set_request_id_header(response):
        response.headers["X-Request-Id"] = getattr(g, "request_id", "")
        return response

    app.register_blueprint(health_bp, url_prefix="/api/v1")
    app.register_blueprint(auth_bp, url_prefix="/api/v1")
    app.register_blueprint(public_bp, url_prefix="/api/v1")
    app.register_blueprint(me_bp, url_prefix="/api/v1")
    app.register_blueprint(needs_bp, url_prefix="/api/v1")
    app.register_blueprint(consents_bp, url_prefix="/api/v1")
    app.register_blueprint(referrals_bp, url_prefix="/api/v1")
    app.register_blueprint(assistant_bp, url_prefix="/api/v1")
    app.register_blueprint(feedback_bp, url_prefix="/api/v1")
    app.register_blueprint(protected_bp, url_prefix="/api/v1")

    @app.errorhandler(AppError)
    def handle_app_error(error: AppError):
        return error_response(
            code=error.code,
            message=error.message,
            status_code=error.status_code,
            details=error.details,
        )

    @app.errorhandler(404)
    def handle_not_found(_error):
        return error_response(
            code="NOT_FOUND",
            message="The requested resource was not found.",
            status_code=404,
        )

    @app.errorhandler(405)
    def handle_method_not_allowed(_error):
        return error_response(
            code="METHOD_NOT_ALLOWED",
            message="HTTP method not allowed for this endpoint.",
            status_code=405,
        )

    @app.errorhandler(500)
    def handle_internal_error(_error):
        return error_response(
            code="INTERNAL_SERVER_ERROR",
            message="An unexpected server error occurred.",
            status_code=500,
        )

    return app
