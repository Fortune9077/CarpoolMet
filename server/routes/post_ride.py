from flask import Blueprint, jsonify, request

from db import get_db
from ride_validation import validate_ride_input
from routes.auth import read_token

post_ride_bp = Blueprint("post_ride", __name__)


def get_logged_in_user():
    # the browser sends:  Authorization: Bearer <token>
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        return None
    token = header[len("Bearer "):]
    return read_token(token)


@post_ride_bp.post("/rides")
def post_ride():
    # step 1: who is this? no valid token means not logged in
    user = get_logged_in_user()
    if user is None:
        return jsonify(error="Please log in"), 401

    # step 2: check the ride details (the browser is never trusted)
    data = request.get_json(silent=True) or {}
    error = validate_ride_input(data)
    if error:
        return jsonify(error=error), 400

    # step 3: save the ride (the ? stops SQL injection)
    departure_time = data["date"] + "T" + data["time"]
    accessible = 1 if data.get("accessible", False) else 0
    conn = get_db()
    cursor = conn.execute(
        "INSERT INTO rides "
        "(pickup, destination, departure_time, seats_available, price, accessible, driver_id) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (data["pickup"], data["destination"], departure_time,
         data["seats"], data["price"], accessible, user["id"]),
    )
    conn.commit()
    ride_id = cursor.lastrowid
    conn.close()

    return jsonify(id=ride_id), 201