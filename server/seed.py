from db import get_db, init_db

# pickup, destination, departure_time, seats_available, price, accessible (1 = yes)
SAMPLE_RIDES = [
    ("Cyncoed Campus", "Cardiff Centre", "2026-11-25T08:30", 3, 2.50, 1),
    ("Cyncoed Campus", "Cardiff Centre", "2026-11-25T17:15", 2, 2.50, 0),
    ("Llandaff Campus", "Cardiff Bay", "2026-11-26T09:00", 1, 3.00, 0),
    ("Penarth", "Cyncoed Campus", "2026-11-26T07:45", 4, 3.50, 1),
    ("Newport", "Llandaff Campus", "2026-11-27T08:00", 2, 4.00, 0),
    ("Pontypridd", "Cyncoed Campus", "2026-11-27T08:15", 3, 4.50, 1),
    ("Cardiff Central Station", "Cyncoed Campus", "2026-11-28T10:30", 2, 2.00, 0),
    ("Cardiff Bay", "Llandaff Campus", "2026-11-28T13:00", 3, 2.50, 1),
]


def seed():
    init_db()
    conn = get_db()
    conn.execute("DELETE FROM rides")  # start afresh so running it twice is safe
    conn.executemany(
        "INSERT INTO rides "
        "(pickup, destination, departure_time, seats_available, price, accessible) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        SAMPLE_RIDES,
    )
    conn.commit()
    conn.close()
    print(f"Seeded {len(SAMPLE_RIDES)} rides.")


if __name__ == "__main__":
    seed()