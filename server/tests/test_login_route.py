import pytest

import db
from app import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    # a secret key and a throwaway database just for the tests
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "test.db"))
    db.init_db()
    return app.test_client()


def test_missing_email_is_refused_with_400(client):
    response = client.post("/auth/login", json={"password": "fake-cassandra-pass"})
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_missing_password_is_refused_with_400(client):
    response = client.post(
        "/auth/login", json={"email": "test.cassandra@outlook.cardiffmet.ac.uk"}
    )
    assert response.status_code == 400


def test_non_university_email_is_refused_with_400(client):
    response = client.post(
        "/auth/login", json={"email": "someone@gmail.com", "password": "fake-cassandra-pass"}
    )
    assert response.status_code == 400
    assert response.get_json()["error"] == "Please use your Cardiff Met email"


def test_unknown_email_is_refused_with_401(client):
    # same message as a wrong password, so nobody can tell which emails exist
    response = client.post(
        "/auth/login",
        json={"email": "nobody@outlook.cardiffmet.ac.uk", "password": "fake-cassandra-pass"},
    )
    assert response.status_code == 401
    assert response.get_json()["error"] == "Invalid email or password"