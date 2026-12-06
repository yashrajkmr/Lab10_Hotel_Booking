CREATE DATABASE IF NOT EXISTS hotel_booking_db;
USE hotel_booking_db;

CREATE TABLE IF NOT EXISTS bookings (
    booking_id INT PRIMARY KEY,
    guest_name VARCHAR(100) NOT NULL,
    room_type VARCHAR(30) NOT NULL,
    nights INT NOT NULL,
    total_amount DECIMAL(10, 2) NOT NULL,
    booking_status VARCHAR(20) NOT NULL
);
