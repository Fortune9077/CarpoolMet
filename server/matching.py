from datetime import datetime, timedelta

def is_time_match(ride_time, requested_time, window_minutes=30):
    try:
        ride = datetime.fromisoformat(ride_time)
        wanted = datetime.fromisoformat(requested_time)
    except (ValueError, TypeError):
        return False
    difference = ride - wanted
    if difference < timedelta(0):
        difference = -difference
    if difference <= timedelta(minutes=window_minutes):
        return True
    else:
        return False