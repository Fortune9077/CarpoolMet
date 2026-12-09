import os
import bcrypt
from flask import Blueprint, jsonify, request
from itsdangerous import BadData, URLSafeTimedSerializer

from auth_validation import validate_login_input
from db import get_db

auth_bp = Blueprint("auth", __name__)


def password_is_correct(typed_password, stored_hash):
    # bcrypt compares what the user typed with the stored hash
    try:
        return bcrypt.checkpw(typed_password.encode("utf-8"), stored_hash.encode("utf-8"))
    except ValueError:
        # bcrypt cannot handle very long passwords, so treat that as wrong
        return False


TOKEN_MAX_AGE = 8 * 60 * 60  # tokens stop working after 8 hours (in seconds)


def get_serializer():
    # the secret key is kept outside the code, in an environment variable
    secret = os.environ.get("SECRET_KEY")
    if not secret:
        raise RuntimeError("SECRET_KEY is not set")
    return URLSafeTimedSerializer(secret)


def make_token(user_id, role):
    return get_serializer().dumps({"id": user_id, "role": role})


def read_token(token, max_age=TOKEN_MAX_AGE):
    # give back the user's details if the token is genuine, otherwise None
    if not isinstance(token, str) or token == "":
        return None
    try:
        return get_serializer().loads(token, max_age=max_age)
    except BadData:
        return None


@auth_bp.post("/auth/login")
def login():
    # read the email and password sent by the browser
    data = request.get_json(silent=True) or {}
    email = data.get("email", "")
    password = data.get("password", "")

    # step 1: check the input (the browser is never trusted)
    error = validate_login_input(email, password)
    if error:
        return jsonify(error=error), 400

    # step 2: find the user (the ? stops SQL injection)
    conn = get_db()
    user = conn.execute(
        "SELECT id, email, password_hash, role FROM users WHERE email = ?",
        (email.lower(),),
    ).fetchone()
    conn.close()

    # step 3: same message whether the email or the password is wrong
    if user is None or not password_is_correct(password, user["password_hash"]):
        return jsonify(error="Invalid email or password"), 401

    # step 4: log in
    token = make_token(user["id"], user["role"])
    return jsonify(
        token=token,
        user={"id": user["id"], "email": user["email"], "role": user["role"]},
    ), 200