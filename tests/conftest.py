import os
import tempfile

import pytest
from werkzeug.security import generate_password_hash

from flask_template import create_app
from flask_template.db import init_db
from flask_template.models import credits, users


@pytest.fixture
def app():
    db_fd, db_path = tempfile.mkstemp()
    app = create_app(
        {
            "TESTING": True,
            "DATABASE": db_path,
            "SECRET_KEY": "test-secret",
            "CSRF_ENABLED": False,
        }
    )

    with app.app_context():
        init_db()

    yield app

    os.close(db_fd)
    os.unlink(db_path)


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def make_user(app):
    """Create a user quickly and give the usual welcome credits."""

    def _make(
        email="test@obmeni.bg",
        password="Test1234!",
        first_name="Тест",
        last_name="Участник",
        *,
        admin=False,
        verified_adult=False,
        birth_year=1990,
    ):
        with app.app_context():
            user_id = users.create(
                first_name,
                last_name,
                email,
                generate_password_hash(password),
                birth_year=birth_year,
                guardian_consent=bool(birth_year and 2026 - birth_year < 18),
            )
            credits.grant_welcome(user_id)
            if admin:
                users.set_admin(user_id, True)
            if verified_adult:
                users.set_verified_adult(user_id, True)
        return user_id

    return _make


@pytest.fixture
def login(client):
    """Sign a test client in with the normal login form."""

    def _login(email="test@obmeni.bg", password="Test1234!"):
        return client.post(
            "/auth/login",
            data={"email": email, "password": password},
            follow_redirects=False,
        )

    return _login
