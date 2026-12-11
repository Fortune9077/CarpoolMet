from datetime import datetime
from flask import Blueprint, jsonify, request
from db import get_db
from matching import is_time_match
from ride_validation import PLACE_CODES

rides_bp = Blueprint("rides", __name__)


@rides_bp.get("/rides")
def search_rides():
    pickup = request.args.get("pickup", "").strip()
    destination = request.args.get("destination", "").strip()
    day = request.args.get("date", "").strip()
    requested_time = request.args.get("time", "").strip()
    accessible_only = request.args.get("accessible", "").strip().lower() == "true"

    # the browser is never trusted, so every input is checked here
    if destination not in PLACE_CODES:
        return jsonify(error="destination is required and must be a valid location"), 400
    if pickup and pickup not in PLACE_CODES:
        return jsonify(error="pickup is not a valid location"), 400
    if day:
        try:
            datetime.strptime(day, "%Y-%m-%d")
        except ValueError:
            return jsonify(error="date must look like 2026-12-10"), 400
    if requested_time:
        try:
            datetime.fromisoformat(requested_time)
        except ValueError:
            return jsonify(error="time must look like 2026-12-10T08:30"), 400

    # the ? placeholders stop SQL injection
    query = "SELECT * FROM rides WHERE destination = ? AND seats_available > 0"
    params = [destination]
    if pickup:
        query += " AND pickup = ?"
        params.append(pickup)
    if day:
        query += " AND departure_time LIKE ?"
        params.append(day + "%")
    if accessible_only:
        query += " AND accessible = 1"

    conn = get_db()
    rows = conn.execute(query + " ORDER BY departure_time", params).fetchall()
    conn.close()

    rides = [dict(row) for row in rows]
    if requested_time:
        rides = [r for r in rides if is_time_match(r["departure_time"], requested_time)]
    for ride in rides:
        ride["accessible"] = bool(ride["accessible"])
    return jsonify(rides=rides)
