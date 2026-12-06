"""Streamlit web application for managing hotel bookings in SQLite or MySQL."""

import pandas as pd
import streamlit as st

from database import (
    VALID_STATUSES,
    add_booking,
    delete_booking,
    get_all_bookings,
    get_booking,
    search_bookings,
    test_connection,
    update_booking,
)

st.set_page_config(
    page_title="Hotel Booking Management System",
    page_icon="🏨",
    layout="wide",
)

st.title("Hotel Booking Management System")
st.caption("A Streamlit and Python DB-API application for managing hotel reservations.")

# Database selection and credentials
with st.sidebar:
    st.header("Database connection")
    database_type = st.radio("Choose database", ["SQLite", "MySQL"])

    mysql_user = ""
    mysql_password = ""
    if database_type == "MySQL":
        mysql_user = st.text_input("MySQL username", value="root")
        mysql_password = st.text_input("MySQL password", type="password")

    check_connection = st.button("Test database connection", use_container_width=True)
    if check_connection:
        ok, message = test_connection(database_type, mysql_user, mysql_password)
        if ok:
            st.success(message)
        else:
            st.error(message)

    st.divider()
    page = st.radio(
        "Navigation",
        ["Dashboard", "Create Booking", "Read Bookings", "Update Booking", "Delete Booking"],
    )
    st.caption("SQLite + MySQL · CRUD operations")


# Show one-time messages after Update/Delete trigger a Streamlit rerun.
flash_message = st.session_state.pop("flash_message", None)
if flash_message:
    if flash_message.get("type") == "success":
        st.success(flash_message.get("text", "Operation completed successfully."))
    else:
        st.error(flash_message.get("text", "The operation could not be completed."))


def display_records(rows):
    """Display returned database rows as an interactive Streamlit table."""
    if not rows:
        st.info("No booking records found.")
        return
    columns = [
        "Booking ID", "Guest Name", "Room Type", "Nights", "Total Amount", "Booking Status"
    ]
    frame = pd.DataFrame(rows, columns=columns)
    st.dataframe(frame, use_container_width=True, hide_index=True)


def show_database_error(error):
    st.error(f"Database operation could not be completed: {error}")


# Dashboard
if page == "Dashboard":
    st.subheader("Booking overview")
    try:
        records = get_all_bookings(database_type, mysql_user, mysql_password)
        total = len(records)
        confirmed = sum(1 for row in records if row[5] == "Confirmed")
        completed = sum(1 for row in records if row[5] == "Completed")
        total_amount = sum(float(row[4]) for row in records)

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total bookings", total)
        c2.metric("Confirmed", confirmed)
        c3.metric("Completed", completed)
        c4.metric("Total booking amount", f"₹{total_amount:,.2f}")

        st.markdown("### Recent bookings")
        display_records(records[-10:][::-1])
    except Exception as error:
        show_database_error(error)


# CREATE
elif page == "Create Booking":
    st.subheader("Add a new booking")
    st.write("Enter the booking details below. All fields are required.")

    with st.form("create_booking_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        booking_id = c1.number_input("Booking ID", min_value=1, step=1, value=1005)
        guest_name = c1.text_input("Guest name", placeholder="Enter guest name")
        room_type = c2.selectbox("Room type", ["Single", "Double", "Deluxe", "Suite"])
        nights = c2.number_input("Number of nights", min_value=1, step=1, value=1)
        total_amount = c1.number_input("Total amount (₹)", min_value=0.0, step=100.0, value=2500.0)
        booking_status = c2.selectbox("Booking status", VALID_STATUSES)
        submitted = st.form_submit_button("Add booking", type="primary", use_container_width=True)

    if submitted:
        if not guest_name.strip():
            st.warning("Guest name cannot be empty.")
        elif total_amount <= 0:
            st.warning("Total amount must be greater than zero.")
        else:
            values = (
                int(booking_id), guest_name.strip(), room_type, int(nights),
                float(total_amount), booking_status,
            )
            ok, message = add_booking(values, database_type, mysql_user, mysql_password)
            if ok:
                st.success(message)
            else:
                st.error(f"Booking was not added: {message}")


# READ
elif page == "Read Bookings":
    st.subheader("View and search bookings")
    try:
        status_filter = st.selectbox("Filter by booking status", ["All"] + VALID_STATUSES)
        search_text = st.text_input("Search by booking ID or guest name", placeholder="e.g. 1001 or Rahul")
        if st.button("Apply filters and search", type="primary"):
            rows = search_bookings(
                database_type, mysql_user, mysql_password,
                status=status_filter, search_text=search_text,
            )
            display_records(rows)
        else:
            rows = get_all_bookings(database_type, mysql_user, mysql_password)
            display_records(rows)
    except Exception as error:
        show_database_error(error)


# UPDATE
elif page == "Update Booking":
    st.subheader("Update an existing booking")
    try:
        records = get_all_bookings(database_type, mysql_user, mysql_password)
        if not records:
            st.info("There are no bookings available to update.")
        else:
            record_ids = [int(row[0]) for row in records]
            selected_id = st.selectbox("Select booking ID", record_ids)
            existing = get_booking(selected_id, database_type, mysql_user, mysql_password)
            if existing:
                st.caption("Current booking details")
                display_records([existing])
                with st.form("update_booking_form"):
                    guest_name = st.text_input("Guest name", value=str(existing[1]), key=f"update_guest_{selected_id}")
                    room_options = ["Single", "Double", "Deluxe", "Suite"]
                    current_room = str(existing[2])
                    if current_room not in room_options:
                        room_options.append(current_room)
                    room_type = st.selectbox(
                        "Room type", room_options,
                        index=room_options.index(current_room), key=f"update_room_{selected_id}",
                    )
                    nights = st.number_input(
                        "Number of nights", min_value=1, step=1,
                        value=int(existing[3]), key=f"update_nights_{selected_id}",
                    )
                    total_amount = st.number_input(
                        "Total amount (₹)", min_value=0.0, step=100.0,
                        value=float(existing[4]), key=f"update_amount_{selected_id}",
                    )
                    current_status = str(existing[5])
                    status_options = VALID_STATUSES.copy()
                    if current_status not in status_options:
                        status_options.append(current_status)
                    booking_status = st.selectbox(
                        "Booking status", status_options,
                        index=status_options.index(current_status), key=f"update_status_{selected_id}",
                    )
                    submitted = st.form_submit_button("Save changes", type="primary")

                if submitted:
                    if not guest_name.strip():
                        st.warning("Guest name cannot be empty.")
                    elif total_amount <= 0:
                        st.warning("Total amount must be greater than zero.")
                    else:
                        ok, message = update_booking(
                            selected_id, guest_name.strip(), room_type, int(nights),
                            float(total_amount), booking_status,
                            database_type, mysql_user, mysql_password,
                        )
                        if ok:
                            st.session_state["flash_message"] = {"type": "success", "text": message}
                            st.rerun()
                        else:
                            st.error(message)
    except Exception as error:
        show_database_error(error)


# DELETE
elif page == "Delete Booking":
    st.subheader("Delete a booking")
    st.warning("Deleting a booking permanently removes that record from the selected database.")
    try:
        records = get_all_bookings(database_type, mysql_user, mysql_password)
        if not records:
            st.info("There are no bookings available to delete.")
        else:
            record_ids = [int(row[0]) for row in records]
            selected_id = st.selectbox("Select booking ID to delete", record_ids)
            selected_record = get_booking(selected_id, database_type, mysql_user, mysql_password)
            st.markdown("**Selected booking**")
            display_records([selected_record] if selected_record else [])
            confirmation = st.checkbox("I confirm that I want to delete this booking.")
            if st.button("Delete booking", type="primary", disabled=not confirmation):
                ok, message = delete_booking(
                    selected_id, database_type, mysql_user, mysql_password
                )
                if ok:
                    st.session_state["flash_message"] = {"type": "success", "text": message}
                    st.rerun()
                else:
                    st.error(message)
    except Exception as error:
        show_database_error(error)
