"""
Basic smoke tests to verify the app factory and core routes load.
"""

import pytest
from app import create_app, db


@pytest.fixture
def client():
    """Create a test client with an in-memory SQLite database."""
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'

    with app.test_client() as client:
        with app.app_context():
            db.create_all()
        yield client


def test_index_loads(client):
    """Landing page should return 200."""
    response = client.get('/')
    assert response.status_code == 200


def test_login_page_loads(client):
    """Login page should return 200."""
    response = client.get('/auth/login')
    assert response.status_code == 200
