from flask import Flask, jsonify
from flask_cors import CORS
from db import init_db
from extensions import socketio
import chat_socket   # loading this file switches the live chat events on
from routes.auth import auth_bp   # the login route from routes/auth.py -louise
from routes.rides import rides_bp
from routes.post_ride import post_ride_bp   # the post ride route from routes/post_ride.py -louise
from routes.admin import admin_bp   # admin-only routes
from routes.bookings import bookings_bp   # book a ride and leave a ride
from routes.chat import chat_bp   # the list of chats and the chat history

ALLOWED_ORIGINS = [
    "http://localhost:3000", "http://127.0.0.1:3000",
    "http://localhost:5500", "http://127.0.0.1:5500",
]

app = Flask(__name__)
CORS(app, origins=ALLOWED_ORIGINS)
app.register_blueprint(auth_bp)   # tells Flask the login route exists -louise
app.register_blueprint(rides_bp)
app.register_blueprint(post_ride_bp)   # tells Flask the post ride route exists -louise
app.register_blueprint(admin_bp)   # tells Flask the admin routes exist
app.register_blueprint(bookings_bp)
app.register_blueprint(chat_bp)

# WebSocket support for the live chat
socketio.init_app(app, cors_allowed_origins=ALLOWED_ORIGINS, async_mode="threading")


@app.get("/health")
def health():
    return jsonify(status="OK")


if __name__ == "__main__":
    init_db()
    # allow_unsafe_werkzeug is needed because this is the development server (see the runbook)
    socketio.run(app, host="0.0.0.0", port=8080, allow_unsafe_werkzeug=True)
