from routes.auth import make_token, read_token


def test_good_token_is_accepted(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    token = make_token(5, "student")
    assert read_token(token) == {"id": 5, "role": "student"}


def test_made_up_token_is_refused(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    assert read_token("not-a-real-token") is None


def test_empty_token_is_refused(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    assert read_token("") is None


def test_changed_token_is_refused(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    token = make_token(5, "student")
    changed = "x" + token[1:]
    assert read_token(changed) is None


def test_token_made_with_a_different_key_is_refused(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "key-one")
    token = make_token(5, "student")
    monkeypatch.setenv("SECRET_KEY", "key-two")
    assert read_token(token) is None


def test_expired_token_is_refused(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    token = make_token(5, "student")
    assert read_token(token, max_age=-1) is None