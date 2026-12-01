from datetime import datetime, timedelta

DEFAULT_WINDOW_MINUTES = 30

def is_time_match(ride_time, requested_time, window_minutes=DEFAULT_WINDOW_MINUTES):
    try:
        ride = datetime.fromisoformat(ride_time)
        wanted = datetime.fromisoformat(requested_time)
    except (ValueError, TypeError):
        return False
    return abs(ride - wanted) <= timedelta(minutes=window_minutes)