from flask import jsonify
from flask_openapi3 import OpenAPI

from app.exceptions import BadRequestException, NotFoundException
from app.utils.validators import ValidationError


def register_exception_handlers(app: OpenAPI) -> None:
    @app.errorhandler(ValidationError)
    def on_validation_error(err: ValidationError):
        return jsonify({"error": "validation_error", "details": err.errors}), 400

    @app.errorhandler(BadRequestException)
    def on_bad_request(err: BadRequestException):
        return jsonify({"error": "bad_request", "detail": err.message}), 400

    @app.errorhandler(NotFoundException)
    def on_not_found(err: NotFoundException):
        return jsonify({"error": "not_found", "detail": err.message}), 404

    @app.errorhandler(404)
    def on_404(_):
        return jsonify({"error": "not_found"}), 404

    @app.errorhandler(405)
    def on_405(_):
        return jsonify({"error": "method_not_allowed"}), 405
