from matching import is_time_match

def test_exact_time_matches():
    assert is_time_match("2026-11-25T08:30", "2026-11-25T08:30") is True

def test_within_window_matches():
    assert is_time_match("2026-11-25T08:45", "2026-11-25T08:30") is True

def test_window_boundary_is_inclusive():
    assert is_time_match("2026-11-25T09:00", "2026-11-25T08:30") is True

def test_outside_window_does_not_match():
    assert is_time_match("2026-11-25T10:00", "2026-11-25T08:30") is False

def test_different_day_does_not_match():
    assert is_time_match("2026-11-26T08:30", "2026-11-25T08:30") is False

def test_invalid_time_returns_false():
    assert is_time_match("not a time", "2026-11-25T08:30") is False