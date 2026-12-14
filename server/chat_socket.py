from flask import request
from flask_socketio import emit, join_room, rooms

from db import get_db
from extensions import socketio
from routes.auth import read_token
from routes.chat import check_message_body, get_role, save_message

# who is connected right now: socket id -> the logged-in user from their token
connected_users = {}


def room_name(ride_id):
    return f"ride-{ride_id}"


def is_whole_number(value):
    return isinstance(value, int) and not isinstance(value, bool)


def remove_user_from_room(user_id, ride_id):
    # used when someone leaves a ride: take every browser of theirs out of the chat room,
    # so they stop receiving that ride's messages straight away
    for sid, user in list(connected_users.items()):
        if user["id"] == user_id:
            socketio.server.leave_room(sid, room_name(ride_id), namespace="/")


def check_part_of_ride(user_id, ride_id):
    # gives back an error message if the person may not use this ride's chat, otherwise None
    conn = get_db()
    role = get_role(conn, ride_id, user_id)
    conn.close()
    if role == "missing":
        return "ride not found"
    if role == "outsider":
        return "you are not part of this ride"
    return None


@socketio.on("connect")
def on_connect(auth):
    # the browser sends its login token when it opens the WebSocket
    token = auth.get("token") if isinstance(auth, dict) else None
    user = read_token(token)
    if user is None:
        return False   # no valid token = the connection is refused
    connected_users[request.sid] = user


@socketio.on("disconnect")
def on_disconnect(*args):
    connected_users.pop(request.sid, None)


@socketio.on("join")
def on_join(data):
    # "join" puts this browser into the chat room for one ride
    user = connected_users.get(request.sid)
    if user is None:
        return
    ride_id = data.get("ride_id") if isinstance(data, dict) else None
    if not is_whole_number(ride_id):
        emit("chat_error", {"error": "ride_id must be a whole number"})
        return
    error = check_part_of_ride(user["id"], ride_id)
    if error:
        emit("chat_error", {"error": error})
        return
    join_room(room_name(ride_id))
    emit("joined", {"ride_id": ride_id})


@socketio.on("send_message")
def on_send_message(data):
    user = connected_users.get(request.sid)
    if user is None:
        return
    data = data if isinstance(data, dict) else {}
    ride_id = data.get("ride_id")
    if not is_whole_number(ride_id) or room_name(ride_id) not in rooms():
        emit("chat_error", {"error": "join the ride chat first"})
        return

    # checked on EVERY message, so someone who has left a ride can never send to it
    error = check_part_of_ride(user["id"], ride_id)
    if error:
        emit("chat_error", {"error": error})
        return

    body, error = check_message_body(data.get("body"))   # the browser is never trusted
    if error:
        emit("chat_error", {"error": error})
        return

    message = save_message(ride_id, user["id"], body)   # sender comes from the token
    # send it to everyone in this ride's room, including the sender
    emit("new_message", message, to=room_name(ride_id))
