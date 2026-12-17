import pytest

import db
from app import app
from seed import seed


@pytest.fixture
def ride_app(tmp_path, monkeypatch):
    # a fresh temporary database for every test, so tests never affect each other
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "test.db"))
    seed()
    # ride 1 (3 seats) is driven by user 1, so there is a driver to chat with.
    # ride 3 (1 seat) has no driver. Users 2 and 3 are passengers in the tests.
    conn = db.get_db()
    conn.execute("UPDATE rides SET driver_id = 1 WHERE id = 1")
    conn.commit()
    conn.close()
    app.config["TESTING"] = True
    return app
