import os
import sys

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from app.config import TEST_FLASK_CONFIG, Settings
from app.extensions import db as _db


@pytest.fixture()
def app():
    """Unit fixture — in-memory SQLite, Celery always-eager, no external services."""
    app = create_app(TEST_FLASK_CONFIG)
    with app.app_context():
        _db.create_all()
    yield app
    with app.app_context():
        _db.session.remove()
        _db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture(scope="session")
def integration_app():
    """Integration fixture — real PostgreSQL from env, runs migrations."""
    settings = Settings()
    config = settings.flask_config()
    config["TESTING"] = True
    config["CELERY_TASK_ALWAYS_EAGER"] = True
    config["CELERY_BROKER_URL"] = "memory://"
    config["CELERY_RESULT_BACKEND"] = "cache+memory://"

    app = create_app(config)
    with app.app_context():
        _db.create_all()
    yield app
    with app.app_context():
        _db.session.remove()
        _db.drop_all()


@pytest.fixture()
def integration_client(integration_app):
    return integration_app.test_client()
