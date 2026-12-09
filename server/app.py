from flask import Flask, jsonify
from flask_cors import CORS
from db import init_db
from routes.auth import auth_bp   # NEW the login route from routes/auth.py -louise
from routes.rides import rides_bp
from routes.post_ride import post_ride_bp   # NEW the post ride route from routes/post_ride.py -louise


app = Flask(__name__)
CORS(app, origins=[
    "http://localhost:3000", "http://127.0.0.1:3000",
    "http://localhost:5500", "http://127.0.0.1:5500",
])
app.register_blueprint(auth_bp)   # NEW tells Flask the login route exists -louise
app.register_blueprint(rides_bp)
app.register_blueprint(post_ride_bp)   # NEW tells Flask the post ride route exists -louise

@app.get("/health")
def health():
    return jsonify(status="OK")

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=8080)