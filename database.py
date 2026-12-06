"""Database connectivity and CRUD functions for the Hotel Booking application."""

from pathlib import Path
import sqlite3

DB_NAME = "hotel_booking_db"
SQLITE_DB_PATH = Path(__file__).with_name("hotel_booking_sqlite.db")
BOOKING_COLUMNS = [
    "booking_id",
    "guest_name",
    "room_type",
    "nights",
    "total_amount",
    "booking_status",
]
VALID_STATUSES = ["Confirmed", "Completed", "Cancelled"]


def get_connection(database_type, mysql_user="", mysql_password=""):
    """Open the selected database and return (connection, SQL placeholder)."""
    if database_type == "SQLite":
        if not SQLITE_DB_PATH.exists():
            raise FileNotFoundError(
                f"SQLite database not found: {SQLITE_DB_PATH.name}. "
                "Copy your existing Lab 9 database file into this project folder."
            )
        connection = sqlite3.connect(str(SQLITE_DB_PATH), timeout=10)
        return connection, "?"

    if database_type == "MySQL":
        if not mysql_user or not mysql_password:
            raise ValueError("Enter your MySQL username and password in the sidebar.")
        try:
            import mysql.connector
        except ImportError as exc:
            raise ImportError(
                "MySQL connector is missing. Run: python -m pip install mysql-connector-python"
            ) from exc

        connection = mysql.connector.connect(
            host="localhost",
            user=mysql_user,
            password=mysql_password,
            database=DB_NAME,
        )
        return connection, "%s"

    raise ValueError("Choose either SQLite or MySQL.")


def test_connection(database_type, mysql_user="", mysql_password=""):
    """Check connectivity and close the connection immediately."""
    connection = None
    cursor = None
    try:
        connection, _ = get_connection(database_type, mysql_user, mysql_password)
        cursor = connection.cursor()
        cursor.execute("SELECT 1")
        cursor.fetchone()
        return True, f"Connected to {database_type} successfully."
    except Exception as exc:
        return False, str(exc)
    finally:
        _close_resources(cursor, connection)


def _close_resources(cursor, connection):
    """Close cursor and connection, whether the database is SQLite or MySQL."""
    try:
        if cursor is not None:
            cursor.close()
    finally:
        if connection is not None:
            connection.close()


def _fetch(query, values, database_type, mysql_user, mysql_password):
    connection = None
    cursor = None
    try:
        connection, _ = get_connection(database_type, mysql_user, mysql_password)
        cursor = connection.cursor()
        cursor.execute(query, values)
        rows = cursor.fetchall()
        return rows
    finally:
        _close_resources(cursor, connection)


def get_all_bookings(database_type, mysql_user="", mysql_password=""):
    query = "SELECT booking_id, guest_name, room_type, nights, total_amount, booking_status FROM bookings ORDER BY booking_id"
    return _fetch(query, (), database_type, mysql_user, mysql_password)


def search_bookings(database_type, mysql_user="", mysql_password="", status="All", search_text=""):
    """Filter by booking status and optionally search ID or guest name."""
    mark = "?" if database_type == "SQLite" else "%s"
    query = "SELECT booking_id, guest_name, room_type, nights, total_amount, booking_status FROM bookings WHERE 1=1"
    values = []

    if status != "All":
        query += f" AND booking_status = {mark}"
        values.append(status)

    if search_text.strip():
        term = search_text.strip()
        if term.isdigit():
            query += f" AND (booking_id = {mark} OR guest_name LIKE {mark})"
            values.extend([int(term), f"%{term}%"])
        else:
            query += f" AND guest_name LIKE {mark}"
            values.append(f"%{term}%")

    query += " ORDER BY booking_id"
    return _fetch(query, tuple(values), database_type, mysql_user, mysql_password)


def get_booking(booking_id, database_type, mysql_user="", mysql_password=""):
    mark = "?" if database_type == "SQLite" else "%s"
    query = (
        "SELECT booking_id, guest_name, room_type, nights, total_amount, booking_status "
        f"FROM bookings WHERE booking_id = {mark}"
    )
    rows = _fetch(query, (booking_id,), database_type, mysql_user, mysql_password)
    return rows[0] if rows else None


def add_booking(values, database_type, mysql_user="", mysql_password=""):
    """Insert one booking using parameterized SQL and a transaction."""
    connection = None
    cursor = None
    try:
        connection, mark = get_connection(database_type, mysql_user, mysql_password)
        cursor = connection.cursor()
        placeholders = ", ".join([mark] * 6)
        query = f"INSERT INTO bookings (booking_id, guest_name, room_type, nights, total_amount, booking_status) VALUES ({placeholders})"
        cursor.execute(query, values)
        connection.commit()
        return True, "Booking added successfully."
    except Exception as exc:
        if connection is not None:
            connection.rollback()
        return False, str(exc)
    finally:
        _close_resources(cursor, connection)


def update_booking(booking_id, guest_name, room_type, nights, total_amount, booking_status,
                   database_type, mysql_user="", mysql_password=""):
    """Update an existing booking using its unique ID."""
    connection = None
    cursor = None
    try:
        connection, mark = get_connection(database_type, mysql_user, mysql_password)
        cursor = connection.cursor()
        query = (
            "UPDATE bookings SET guest_name = " + mark
            + ", room_type = " + mark
            + ", nights = " + mark
            + ", total_amount = " + mark
            + ", booking_status = " + mark
            + " WHERE booking_id = " + mark
        )
        cursor.execute(
            query,
            (guest_name, room_type, nights, total_amount, booking_status, booking_id),
        )
        affected = cursor.rowcount
        connection.commit()
        if affected > 0:
            return True, "Booking updated successfully."
        return False, "No booking was changed. Check the selected booking ID or entered values."
    except Exception as exc:
        if connection is not None:
            connection.rollback()
        return False, str(exc)
    finally:
        _close_resources(cursor, connection)


def delete_booking(booking_id, database_type, mysql_user="", mysql_password=""):
    """Delete one booking using its unique ID."""
    connection = None
    cursor = None
    try:
        connection, mark = get_connection(database_type, mysql_user, mysql_password)
        cursor = connection.cursor()
        cursor.execute(f"DELETE FROM bookings WHERE booking_id = {mark}", (booking_id,))
        affected = cursor.rowcount
        connection.commit()
        if affected > 0:
            return True, "Booking deleted successfully."
        return False, "Booking ID was not found."
    except Exception as exc:
        if connection is not None:
            connection.rollback()
        return False, str(exc)
    finally:
        _close_resources(cursor, connection)
