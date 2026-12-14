from datetime import date, timedelta
from db import get_db, init_db

# pickup, destination, days_after_start, time, seats_available, price, accessible (1 = yes)
# pickup and destination are place codes (the same codes as the post and search forms)
SAMPLE_RIDES = [
    ("cyncoed", "city-centre", 1, "08:30", 3, 2.50, 1),
    ("cyncoed", "city-centre", 1, "17:15", 2, 2.50, 0),
    ("llandaff", "crown-place", 2, "09:00", 1, 3.00, 0),
    ("plas-gwyn", "cyncoed", 2, "07:45", 4, 3.50, 1),
    ("blackweir-lodge", "llandaff", 3, "08:00", 2, 4.00, 0),
    ("adams-street-gardens", "cyncoed", 3, "08:15", 3, 4.50, 1),
    ("city-centre", "cyncoed", 4, "10:30", 2, 2.00, 0),
    ("zenith", "llandaff", 4, "13:00", 3, 2.50, 1),
]


def seed(start_date=None):
    # the sample rides start the day after start_date (today by default),
    # so the demo data never goes out of date
    start = start_date or date.today()
    rows = [
        (pickup, destination, f"{start + timedelta(days=days)}T{time}", seats, price, accessible)
        for pickup, destination, days, time, seats, price, accessible in SAMPLE_RIDES
    ]
    init_db()
    conn = get_db()
    conn.execute("DELETE FROM messages")   # start afresh so running it twice is safe
    conn.execute("DELETE FROM bookings")
    conn.execute("DELETE FROM rides")
    conn.executemany(
        "INSERT INTO rides "
        "(pickup, destination, departure_time, seats_available, price, accessible) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        rows,
    )
    conn.commit()
    conn.close()
    print(f"Seeded {len(rows)} rides.")


if __name__ == "__main__":
    seed()