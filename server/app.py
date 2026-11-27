from flask import Flask, jsonify
from db import init_db

app = Flask(__name__)

@app.get("/health")
def health():
    return jsonify(status="OK")

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=8080)