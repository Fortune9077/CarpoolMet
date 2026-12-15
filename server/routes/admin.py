from flask import Blueprint, jsonify

from db import get_db
from routes.post_ride import get_logged_in_user

admin_bp = Blueprint("admin", __name__)


@admin_bp.get("/admin/users")
def list_users():
    # step 1: who is this? no valid token means not logged in
    user = get_logged_in_user()
    if user is None:
        return jsonify(error="Please log in"), 401

    # step 2: are they allowed? only the admin role may see this
    if user.get("role") != "admin":
        return jsonify(error="Admins only"), 403

    # step 3: give back the users, with how many rides each has posted and booked
    # (the password hash is never selected, so it can never be sent)
    conn = get_db()
    rows = conn.execute(
        "SELECT u.id, u.email, u.role, "
        "       (SELECT COUNT(*) FROM rides r WHERE r.driver_id = u.id) AS rides_posted, "
        "       (SELECT COUNT(*) FROM bookings b WHERE b.user_id = u.id) AS rides_booked "
        "FROM users u ORDER BY u.id"
    ).fetchall()
    conn.close()
    return jsonify(users=[dict(row) for row in rows])
