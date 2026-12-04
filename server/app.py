from flask import Flask, jsonify
from db import init_db
from routes.auth import auth_bp   # NEW the login route from routes/auth.py -louise

app = Flask(__name__)
app.register_blueprint(auth_bp)   # NEW tells Flask the login route exists -louise

@app.get("/health")
def health():
    return jsonify(status="OK")

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=8080)