CREATE TABLE IF NOT EXISTS rides (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pickup TEXT NOT NULL,
    destination TEXT NOT NULL,
    departure_time TEXT NOT NULL,
    seats_available INTEGER NOT NULL CHECK (seats_available BETWEEN 0 AND 6),
    price REAL NOT NULL CHECK (price >= 0),
    accessible INTEGER NOT NULL DEFAULT 0
);