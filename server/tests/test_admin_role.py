import pytest

import db
from app import app
from seed_users import seed_users


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "test.db"))
    seed_users()
    return app.test_client()


def token_for(client, email, password):
    res = client.post("/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200
    return res.get_json()["token"]


def auth(token):
    return {"Authorization": f"Bearer {token}"}


def admin_token(client):
    return token_for(client, "test.admin@outlook.cardiffmet.ac.uk", "fake-admin-pass")


def test_admin_can_see_the_user_list(client):
    res = client.get("/admin/users", headers=auth(admin_token(client)))
    assert res.status_code == 200
    users = res.get_json()["users"]
    assert len(users) == 4
    # the password hash is never sent
    assert set(users[0].keys()) == {"id", "email", "role", "rides_posted", "rides_booked"}


def test_student_is_refused_with_403(client):
    token = token_for(client, "test.cassandra@outlook.cardiffmet.ac.uk", "fake-cassandra-pass")
    assert client.get("/admin/users", headers=auth(token)).status_code == 403


def test_not_logged_in_is_refused_with_401(client):
    assert client.get("/admin/users").status_code == 401


def test_fake_token_is_refused_with_401(client):
    assert client.get("/admin/users", headers=auth("not-a-real-token")).status_code == 401


def test_login_reports_the_role(client):
    res = client.post("/auth/login", json={
        "email": "test.admin@outlook.cardiffmet.ac.uk", "password": "fake-admin-pass"})
    assert res.get_json()["user"]["role"] == "admin"


def test_user_list_counts_posted_and_booked_rides(ride_app):
    # ride 1 is driven by user 1 (set up in conftest.py); user 2 books it
    from routes.auth import make_token
    seed_users()
    client = ride_app.test_client()
    client.post("/rides/1/book", headers=auth(make_token(2, "student")))

    admin = token_for(client, "test.admin@outlook.cardiffmet.ac.uk", "fake-admin-pass")
    users = {u["id"]: u for u in client.get("/admin/users", headers=auth(admin)).get_json()["users"]}
    assert users[1]["rides_posted"] == 1 and users[1]["rides_booked"] == 0
    assert users[2]["rides_posted"] == 0 and users[2]["rides_booked"] == 1
