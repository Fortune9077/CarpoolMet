from datetime import datetime

# The 8 place codes from the post form (to be agreed with the team)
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
    # the right length stops things like 2026-1-5
    if len(date) != 10 or len(time) != 5:
        return "date must look like 2026-12-10 and time like 08:30"
    try:
        datetime.strptime(date, "%Y-%m-%d")
        datetime.strptime(time, "%H:%M")
    except ValueError:
        return "date or time is not valid"
    return None


def check_seats(seats):
    if not isinstance(seats, int):
        return "seats must be a whole number"
    if seats < MIN_SEATS or seats > MAX_SEATS:
        return f"seats must be between {MIN_SEATS} and {MAX_SEATS}"
    return None


def check_price(price):
    if not isinstance(price, (int, float)):
        return "price must be a number"
    # written this way round so it also catches "not a number" values
    if not price >= 0:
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

    error = check_places(data["pickup"], data["destination"])
    if error:
        return error

    error = check_date_and_time(data["date"], data["time"])
    if error:
        return error

    error = check_seats(data["seats"])
    if error:
        return error

    return check_price(data["price"])