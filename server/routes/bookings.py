import sqlite3

from flask import Blueprint, jsonify

from chat_socket import remove_user_from_room, room_name
from db import get_db
from extensions import socketio
from routes.chat import get_role, save_message
from routes.post_ride import get_logged_in_user

bookings_bp = Blueprint("bookings", __name__)


def tell_the_ride(ride_id, user_id, text):
    # saves a notice in the ride's chat and sends it live to everyone still in the room
    message = save_message(ride_id, user_id, text, is_system=True)
    socketio.emit("new_message", message, to=room_name(ride_id))


@bookings_bp.post("/rides/<int:ride_id>/book")
def book_ride(ride_id):
    user = get_logged_in_user()
    if user is None:
        return jsonify(error="Please log in"), 401

    conn = get_db()
    role = get_role(conn, ride_id, user["id"])
    if role == "missing":
        conn.close()
        return jsonify(error="ride not found"), 404
    if role == "driver":
        conn.close()
        return jsonify(error="You cannot book your own ride"), 403
    if role == "passenger":
        conn.close()
        return jsonify(error="You have already booked this ride"), 409

    try:
        conn.execute("INSERT INTO bookings (ride_id, user_id) VALUES (?, ?)", (ride_id, user["id"]))
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify(error="You have already booked this ride"), 409

    # take one seat. "AND seats_available > 0" is checked in the same step as the change,
    # so two people booking the last seat at once can never both get it
    cursor = conn.execute(
        "UPDATE rides SET seats_available = seats_available - 1 "
        "WHERE id = ? AND seats_available > 0",
        (ride_id,),
    )
    if cursor.rowcount == 0:
        conn.rollback()   # undo the booking row, there was no seat
        conn.close()
        return jsonify(error="No seats left on this ride"), 409
    conn.commit()
    seats_left = conn.execute(
        "SELECT seats_available FROM rides WHERE id = ?", (ride_id,)
    ).fetchone()["seats_available"]
    conn.close()

    tell_the_ride(ride_id, user["id"], "A passenger has joined this ride.")
    return jsonify(ride_id=ride_id, seats_available=seats_left), 201


@bookings_bp.delete("/rides/<int:ride_id>/booking")
def leave_ride(ride_id):
    user = get_logged_in_user()
    if user is None:
        return jsonify(error="Please log in"), 401

    conn = get_db()
    role = get_role(conn, ride_id, user["id"])
    if role == "missing":
        conn.close()
        return jsonify(error="ride not found"), 404
    if role == "driver":
        conn.close()
        return jsonify(error="The driver cannot leave their own ride"), 403
    if role == "outsider":
        conn.close()
        return jsonify(error="You have not booked this ride"), 404

    # remove the booking and give the seat back (a ride never has more than 6)
    conn.execute("DELETE FROM bookings WHERE ride_id = ? AND user_id = ?", (ride_id, user["id"]))
    conn.execute(
        "UPDATE rides SET seats_available = seats_available + 1 "
        "WHERE id = ? AND seats_available < 6",
        (ride_id,),
    )
    conn.commit()
    conn.close()

    # first take the leaver out of the live chat room, then tell the people who are left
    remove_user_from_room(user["id"], ride_id)
    tell_the_ride(ride_id, user["id"], "A passenger has left this ride.")
    return jsonify(message="You have left this ride")
