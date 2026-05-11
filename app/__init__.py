from flask_openapi3 import Info, OpenAPI

from app.extensions import celery, db
from app.utils.logging import configure_logging, get_logger

_info = Info(title="Notification Service", version="1.0.0")


def _init_celery(app: OpenAPI) -> None:
    celery.conf.update(
        broker_url=app.config["CELERY_BROKER_URL"],
        result_backend=app.config["CELERY_RESULT_BACKEND"],
        task_serializer="json",
        accept_content=["json"],
        result_serializer="json",
        timezone="UTC",
        enable_utc=True,
        task_always_eager=app.config.get("CELERY_TASK_ALWAYS_EAGER", False),
    )

    class FlaskTask(celery.Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)

    celery.Task = FlaskTask


def create_app(flask_config: dict | None = None) -> OpenAPI:
    if flask_config is None:
        from app.config import Settings

        flask_config = Settings().flask_config()

    configure_logging(flask_config.get("LOG_LEVEL"))
    log = get_logger("app")

    app = OpenAPI(__name__, info=_info)
    app.config.from_mapping(flask_config)

    db.init_app(app)
    _init_celery(app)

    from app import tasks  # noqa: F401
    from app.api.exception_handlers import register_exception_handlers
    from app.api.notifications import bp as notifications_bp

    app.register_api(notifications_bp)
    register_exception_handlers(app)

    log.info("flask app initialized", extra={"event": "app.init"})
    return app
