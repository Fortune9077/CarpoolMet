import bcrypt
from db import get_db, init_db

# fake user for testing only (email, password, role)
TEST_USERS = [
    ("test.cassandra@outlook.cardiffmet.ac.uk", "fake-cassandra-pass", "student"),
    ("test.jonathan@outlook.cardiffmet.ac.uk", "fake-jonathan-pass", "student"),
    ("test.tobias@outlook.cardiffmet.ac.uk", "fake-tobias-pass", "student"),
    ("test.admin@outlook.cardiffmet.ac.uk", "fake-admin-pass", "admin"),
]


def seed_users():
    init_db()
    conn = get_db()
    conn.execute("DELETE FROM users")  # start afresh so running it twice is safe
    for email, password, role in TEST_USERS:
        # turn the password into a bcrypt hash, so the real password is never stored
        password_hash = bcrypt.hashpw(
            password.encode("utf-8"), bcrypt.gensalt()
        ).decode("utf-8")
        conn.execute(
            "INSERT INTO users (email, password_hash, role) VALUES (?, ?, ?)",
            (email, password_hash, role),
        )
    conn.commit()
    conn.close()
    print(f"Seeded {len(TEST_USERS)} users.")


if __name__ == "__main__":
    seed_users()