import math
from datetime import datetime

# 8 places for pick up and drop off
PLACE_CODES = [
    "llandaff",
    "cyncoed",
    "zenith",
    "adams-street-gardens",
    "crown-place",
    "blackweir-lodge",
    "plas-gwyn",
    "city-centre",
]
MIN_SEATS = 1
MAX_SEATS = 6
REQUIRED_FIELDS = ["pickup", "destination", "date", "time", "seats", "price"]


def check_places(pickup, destination):
    if pickup not in PLACE_CODES:
        return "pickup is not a valid location"
    if destination not in PLACE_CODES:
        return "destination is not a valid location"
    if pickup == destination:
        return "pickup and destination must be different"
    return None


def check_date_and_time(date, time):
    if not isinstance(date, str) or not isinstance(time, str):
        return "date and time must be text"
    try:
        parsed_date = datetime.strptime(date, "%Y-%m-%d")
        parsed_time = datetime.strptime(time, "%H:%M")
    except ValueError:
        return "date or time is not valid"
    
    if parsed_date.strftime("%Y-%m-%d") != date or parsed_time.strftime("%H:%M") != time:
        return "date must look like 2026-12-10 and time like 08:30"
    return None


def check_seats(seats):
    
    if not isinstance(seats, int) or isinstance(seats, bool):
        return "seats must be a whole number"
    if seats < MIN_SEATS or seats > MAX_SEATS:
        return f"seats must be between {MIN_SEATS} and {MAX_SEATS}"
    return None


def check_price(price):
    if not isinstance(price, (int, float)) or isinstance(price, bool):
        return "price must be a number"
    if not math.isfinite(price) or price < 0:
        return "price must be 0 or more"
    return None


def validate_ride_input(data):
    if not isinstance(data, dict):
        return "ride details must be sent as an object"
    for field in REQUIRED_FIELDS:
        if field not in data:
            return f"{field} is required"
    if "accessible" in data and not isinstance(data["accessible"], bool):
        return "accessible must be true or false"

    checks = [
        check_places(data["pickup"], data["destination"]),
        check_date_and_time(data["date"], data["time"]),
        check_seats(data["seats"]),
        check_price(data["price"]),
    ]
    for error in checks:
        if error:
            return error
    return None