import pytest
import db
from app import app
from seed import seed


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "test.db"))
    seed()
    app.config["TESTING"] = True
    return app.test_client()


def test_search_returns_matching_ride(client):
    res = client.get("/rides?destination=Cardiff%20Centre&time=2026-11-25T08:30")
    assert res.status_code == 200
    rides = res.get_json()["rides"]
    assert len(rides) == 1
    assert rides[0]["departure_time"] == "2026-11-25T08:30"


def test_search_with_no_matches_returns_empty_list(client):
    res = client.get("/rides?destination=Swansea")
    assert res.status_code == 200
    assert res.get_json()["rides"] == []


def test_search_without_destination_is_rejected(client):
    res = client.get("/rides")
    assert res.status_code == 400
    assert "destination" in res.get_json()["error"]