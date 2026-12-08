from datetime import datetime
from flask import Blueprint, jsonify, request
from db import get_db
from matching import is_time_match

rides_bp = Blueprint("rides", __name__)


@rides_bp.get("/rides")
def search_rides():
    pickup = request.args.get("pickup", "").strip()
    destination = request.args.get("destination", "").strip()
    requested_time = request.args.get("time", "").strip()

    if not destination:
        return jsonify(error="destination is required"), 400
    if len(destination) > 100 or len(pickup) > 100:
        return jsonify(error="pickup and destination must be 100 characters or fewer"), 400
    if requested_time:
        try:
            datetime.fromisoformat(requested_time)
        except ValueError:
            return jsonify(error="time must look like 2026-11-25T08:30"), 400

    query = "SELECT * FROM rides WHERE destination LIKE ? AND seats_available > 0"
    params = [f"%{destination}%"]
    if pickup:
        query += " AND pickup LIKE ?"
        params.append(f"%{pickup}%")

    conn = get_db()
    rows = conn.execute(query, params).fetchall()
    conn.close()

    rides = [dict(row) for row in rows]
    if requested_time:
        rides = [r for r in rides if is_time_match(r["departure_time"], requested_time)]
    for ride in rides:
        ride["accessible"] = bool(ride["accessible"])
    return jsonify(rides=rides)