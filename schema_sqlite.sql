CREATE TABLE IF NOT EXISTS bookings (
    booking_id INTEGER PRIMARY KEY,
    guest_name TEXT NOT NULL,
    room_type TEXT NOT NULL,
    nights INTEGER NOT NULL,
    total_amount REAL NOT NULL,
    booking_status TEXT NOT NULL
);
