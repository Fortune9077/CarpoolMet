from flask import Blueprint, jsonify, request

from db import get_db
from routes.post_ride import get_logged_in_user

chat_bp = Blueprint("chat", __name__)

MAX_MESSAGE_LENGTH = 500


def get_role(conn, ride_id, user_id):
    # who is this person on this ride?
    #   "missing"   = the ride does not exist
    #   "driver"    = they posted the ride
    #   "passenger" = they booked a seat
    #   "outsider"  = they are not part of the ride, so they must not see its chat
    ride = conn.execute("SELECT driver_id FROM rides WHERE id = ?", (ride_id,)).fetchone()
    if ride is None:
        return "missing"
    if ride["driver_id"] == user_id:
        return "driver"
    booked = conn.execute(
        "SELECT 1 FROM bookings WHERE ride_id = ? AND user_id = ?", (ride_id, user_id)
    ).fetchone()
    return "passenger" if booked else "outsider"


def check_message_body(body):
    # gives back (clean_body, None) if the message is allowed, otherwise (None, error message)
    if not isinstance(body, str) or body.strip() == "":
        return None, "message cannot be empty"
    body = body.strip()
    if len(body) > MAX_MESSAGE_LENGTH:
        return None, f"message must be {MAX_MESSAGE_LENGTH} characters or fewer"
    return body, None


def save_message(ride_id, sender_id, body, is_system=False):
    # saves a message and gives it back as a dictionary
    # (is_system is True for notices like "A passenger has left this ride.")
    conn = get_db()
    cursor = conn.execute(
        "INSERT INTO messages (ride_id, sender_id, body, is_system) VALUES (?, ?, ?, ?)",
        (ride_id, sender_id, body, 1 if is_system else 0),
    )
    conn.commit()
    row = conn.execute(
        "SELECT id, ride_id, sender_id, body, is_system, sent_at FROM messages WHERE id = ?",
        (cursor.lastrowid,),
    ).fetchone()
    conn.close()
    message = dict(row)
    message["is_system"] = bool(message["is_system"])
    return message


@chat_bp.get("/my-chats")
def my_chats():
    # the list of conversations: every ride I drive and every ride I have booked
    user = get_logged_in_user()
    if user is None:
        return jsonify(error="Please log in"), 401

    conn = get_db()
    rows = conn.execute(
        "SELECT id, pickup, destination, departure_time, "
        "       CASE WHEN driver_id = ? THEN 'driver' ELSE 'passenger' END AS role "
        "FROM rides "
        "WHERE driver_id = ? OR id IN (SELECT ride_id FROM bookings WHERE user_id = ?) "
        "ORDER BY departure_time",
        (user["id"], user["id"], user["id"]),
    ).fetchall()
    conn.close()

    chats = [
        {
            "ride_id": row["id"],
            "pickup": row["pickup"],
            "destination": row["destination"],
            "departure_time": row["departure_time"],
            "role": row["role"],
        }
        for row in rows
    ]
    return jsonify(user_id=user["id"], chats=chats)


@chat_bp.get("/rides/<int:ride_id>/messages")
def list_messages(ride_id):
    # the chat history (the live messages arrive over the WebSocket instead)
    user = get_logged_in_user()
    if user is None:
        return jsonify(error="Please log in"), 401

    after = request.args.get("after", "0")
    if not after.isdigit():
        return jsonify(error="after must be a whole number"), 400

    conn = get_db()
    role = get_role(conn, ride_id, user["id"])
    if role == "missing":
        conn.close()
        return jsonify(error="ride not found"), 404
    if role == "outsider":
        conn.close()
        return jsonify(error="You are not part of this ride"), 403

    rows = conn.execute(
        "SELECT id, ride_id, sender_id, body, is_system, sent_at FROM messages "
        "WHERE ride_id = ? AND id > ? ORDER BY id",
        (ride_id, int(after)),
    ).fetchall()
    conn.close()

    messages = []
    for row in rows:
        message = dict(row)
        message["is_system"] = bool(message["is_system"])
        messages.append(message)
    return jsonify(messages=messages)
