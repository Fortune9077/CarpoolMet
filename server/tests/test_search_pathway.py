from datetime import date

import pytest

import db
from app import app
from seed import seed
from seed_users import seed_users

START = date(2026, 12, 10)  # seeded rides are on 11th, 12th, 13th and 14th December


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "test.db"))
    seed(start_date=START)
    seed_users()
    app.config["TESTING"] = True
    return app.test_client()


def search(client, query):
    return client.get("/rides?" + query)


# ---- the search pathway ----

def test_search_by_places_returns_matching_rides(client):
    res = search(client, "pickup=cyncoed&destination=city-centre")
    assert res.status_code == 200
    assert len(res.get_json()["rides"]) == 2


def test_search_with_time_returns_only_the_nearby_ride(client):
    res = search(client, "pickup=cyncoed&destination=city-centre&time=2026-12-11T08:30")
    rides = res.get_json()["rides"]
    assert len(rides) == 1
    assert rides[0]["departure_time"] == "2026-12-11T08:30"


def test_search_by_date(client):
    res = search(client, "destination=llandaff&date=2026-12-13")
    rides = res.get_json()["rides"]
    assert len(rides) == 1
    assert rides[0]["pickup"] == "blackweir-lodge"


def test_accessible_only_filter(client):
    res = search(client, "destination=cyncoed&accessible=true")
    rides = res.get_json()["rides"]
    assert len(rides) == 2
    assert all(r["accessible"] is True for r in rides)


def test_no_matches_gives_an_empty_list(client):
    res = search(client, "destination=zenith")
    assert res.status_code == 200
    assert res.get_json()["rides"] == []


# ---- rejected input ----

def test_missing_destination_is_rejected(client):
    res = search(client, "pickup=cyncoed")
    assert res.status_code == 400
    assert "destination" in res.get_json()["error"]


def test_unknown_place_is_rejected(client):
    assert search(client, "destination=mars").status_code == 400


def test_bad_date_is_rejected(client):
    assert search(client, "destination=cyncoed&date=banana").status_code == 400


def test_bad_time_is_rejected(client):
    assert search(client, "destination=cyncoed&time=banana").status_code == 400


def test_sql_injection_attempt_is_rejected(client):
    res = search(client, "destination=cyncoed' OR '1'='1")
    assert res.status_code == 400


# ---- the whole feature: log in -> post a ride -> find it ----

def login(client, password="fake-cassandra-pass"):
    return client.post("/auth/login", json={
        "email": "test.cassandra@outlook.cardiffmet.ac.uk",
        "password": password,
    })


def test_full_pathway_login_post_then_search(client):
    res = login(client)
    assert res.status_code == 200
    token = res.get_json()["token"]

    ride = {"pickup": "zenith", "destination": "plas-gwyn", "date": "2026-12-20",
            "time": "09:00", "seats": 2, "price": 1.5}
    res = client.post("/rides", json=ride, headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 201

    res = search(client, "pickup=zenith&destination=plas-gwyn&date=2026-12-20")
    rides = res.get_json()["rides"]
    assert len(rides) == 1
    assert rides[0]["seats_available"] == 2


def test_wrong_password_cannot_log_in(client):
    assert login(client, password="not-the-password").status_code == 401


def test_cannot_post_a_ride_when_not_logged_in(client):
    ride = {"pickup": "zenith", "destination": "plas-gwyn", "date": "2026-12-20",
            "time": "09:00", "seats": 2, "price": 1.5}
    assert client.post("/rides", json=ride).status_code == 401
    assert search(client, "pickup=zenith&destination=plas-gwyn").get_json()["rides"] == []