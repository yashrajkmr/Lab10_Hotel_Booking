# Hotel Booking Management System — Lab 10

A beginner-friendly Streamlit web application that reuses the Hotel Booking database from Lab 9 and provides CRUD operations using Python DB-API with SQLite and MySQL.

## Features

- Select SQLite or MySQL from the sidebar.
- Test the database connection.
- Dashboard with booking counts and total booking amount.
- Create bookings through a validated Streamlit form.
- Read all bookings in a table, filter by booking status, and search by booking ID or guest name.
- Select an existing booking, view its current details, and update it.
- Select a booking and confirm before deleting it.
- Parameterized SQL for all values, transaction commit/rollback, and cursor/connection closure.

## Project files

```text
Lab10_Hotel_Booking/
├── app.py             # Streamlit interface and navigation
├── database.py        # SQLite/MySQL connections and CRUD functions
├── requirements.txt   # Required Python packages
├── README.md          # Setup and usage instructions
└── hotel_booking_sqlite.db  # Copy this from your Lab 9 project; not included in this ZIP
```

## Setup

1. Install Python 3.10 or newer.
2. Copy your existing `hotel_booking_sqlite.db` from the Lab 9 project into this folder. Do not create a new database if you already have your Lab 9 database.
3. Make sure the MySQL Server service is running and that the Lab 9 database `hotel_booking_db` and table `bookings` exist.
4. Open a terminal in this folder and install dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

5. Start the app:

   ```powershell
   python -m streamlit run app.py
   ```

6. Open the browser address shown by Streamlit, normally `http://localhost:8501`.

## Database connection

- **SQLite:** The app reads `hotel_booking_sqlite.db` located beside `app.py`.
- **MySQL:** Select MySQL in the sidebar and enter the same local MySQL username/password used in Lab 9. The app connects to the existing `hotel_booking_db` database on `localhost`.

The application does not automatically replace or reseed either Lab 9 database.

## Database structure reused from Lab 9

`bookings(booking_id, guest_name, room_type, nights, total_amount, booking_status)`

## Note about public deployment

This project is configured for local demonstration against the databases created in Lab 9. A public cloud deployment cannot access a MySQL server running only on your laptop or a local SQLite file. Public deployment would require a hosted database and appropriate secrets/configuration.
