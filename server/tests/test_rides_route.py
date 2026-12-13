import pytest

import db
from app import app
from routes.auth import make_token


@pytest.fixture
def client(tmp_path, monkeypatch):
    # a secret key just for the tests
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    # a throwaway database, so the real carpoolmet.db is never touched
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "test.db"))
    db.init_db()
    return app.test_client()


def good_ride():
    return {
        "pickup": "cyncoed",
        "destination": "city-centre",
        "date": "2026-12-10",
        "time": "08:30",
        "seats": 3,
        "price": 2.50,
        "accessible": True,
    }


def logged_in():
    token = make_token(1, "student")
    return {"Authorization": f"Bearer {token}"}


def count_rides():
    conn = db.get_db()
    total = conn.execute("SELECT COUNT(*) FROM rides").fetchone()[0]
    conn.close()
    return total


def test_no_token_is_refused(client):
    response = client.post("/rides", json=good_ride())
    assert response.status_code == 401


def test_fake_token_is_refused(client):
    headers = {"Authorization": "Bearer not-a-real-token"}
    response = client.post("/rides", json=good_ride(), headers=headers)
    assert response.status_code == 401


def test_bad_ride_is_refused_with_400(client):
    ride = good_ride()
    ride["seats"] = 99
    response = client.post("/rides", json=ride, headers=logged_in())
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_good_ride_returns_201(client):
    response = client.post("/rides", json=good_ride(), headers=logged_in())
    assert response.status_code == 201
    assert "id" in response.get_json()


def test_good_ride_is_saved(client):
    client.post("/rides", json=good_ride(), headers=logged_in())
    conn = db.get_db()
    ride = conn.execute("SELECT * FROM rides").fetchone()
    conn.close()
    assert ride["pickup"] == "cyncoed"
    assert ride["destination"] == "city-centre"
    assert ride["departure_time"] == "2026-12-10T08:30"
    assert ride["seats_available"] == 3
    assert ride["price"] == 2.50
    assert ride["accessible"] == 1


def test_accessible_defaults_to_no(client):
    ride = good_ride()
    del ride["accessible"]
    client.post("/rides", json=ride, headers=logged_in())
    conn = db.get_db()
    saved = conn.execute("SELECT accessible FROM rides").fetchone()
    conn.close()
    assert saved["accessible"] == 0


def test_nothing_is_saved_when_refused(client):
    bad_ride = good_ride()
    bad_ride["pickup"] = "mars"
    client.post("/rides", json=good_ride())  # no token
    client.post("/rides", json=bad_ride, headers=logged_in())  # bad data
    assert count_rides() == 0

def test_ride_remembers_who_posted_it(client):
    # logged_in() makes a token for user id 1, so the driver should be 1
    client.post("/rides", json=good_ride(), headers=logged_in())
    conn = db.get_db()
    ride = conn.execute("SELECT * FROM rides").fetchone()
    conn.close()
    assert ride["driver_id"] == 1