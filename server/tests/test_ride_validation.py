from ride_validation import validate_ride_input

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


def test_good_ride_is_accepted():
    assert validate_ride_input(good_ride()) is None


def test_accessible_is_optional():
    ride = good_ride()
    del ride["accessible"]
    assert validate_ride_input(ride) is None


def test_accessible_must_be_true_or_false():
    ride = good_ride()
    ride["accessible"] = "banana"
    assert validate_ride_input(ride) is not None


def test_unknown_pickup_is_rejected():
    ride = good_ride()
    ride["pickup"] = "mars"
    assert validate_ride_input(ride) is not None


def test_pickup_and_destination_cannot_be_the_same():
    ride = good_ride()
    ride["destination"] = ride["pickup"]
    assert validate_ride_input(ride) is not None


def test_missing_field_is_rejected():
    ride = good_ride()
    del ride["seats"]
    assert validate_ride_input(ride) is not None


def test_zero_seats_is_rejected():
    ride = good_ride()
    ride["seats"] = 0
    assert validate_ride_input(ride) is not None


def test_more_than_six_seats_is_rejected():
    ride = good_ride()
    ride["seats"] = 7
    assert validate_ride_input(ride) is not None


def test_negative_price_is_rejected():
    ride = good_ride()
    ride["price"] = -1
    assert validate_ride_input(ride) is not None


def test_price_must_be_a_number():
    ride = good_ride()
    ride["price"] = "free"
    assert validate_ride_input(ride) is not None


def test_impossible_date_is_rejected():
    ride = good_ride()
    ride["date"] = "2026-13-45"
    assert validate_ride_input(ride) is not None