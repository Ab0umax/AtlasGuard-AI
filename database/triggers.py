import sqlite3
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from auth import log_in
from init_db import connect_db

# CREATE TRIGGERS
def insert_message():
    c, conn = connect_db()
    try:
        user_id = int(log_in.user())
        c.executescript(f"""
            CREATE TRIGGER IF NOT EXISTS adding_user
            AFTER INSERT ON users
            BEGIN
                INSERT INTO recoding_history(
                    user_id, trigger_messages
                )
                VALUES (
                    {user_id},
                    'adding ' || NEW.serial_number ||
                    ' to the users table'
                );
            END;

            CREATE TRIGGER IF NOT EXISTS adding_camera
            AFTER INSERT ON camera
            BEGIN
                INSERT INTO recoding_history(
                    user_id, trigger_messages
                )
                VALUES (
                    {user_id},
                    'adding ' || NEW.serial_number ||
                    ' to the camera table'
                );
            END;

            CREATE TRIGGER IF NOT EXISTS adding_citizen
            AFTER INSERT ON citizen
            BEGIN
                INSERT INTO recoding_history(
                    user_id, trigger_messages
                )
                VALUES (
                    {user_id},
                    'adding ' || NEW.cin ||
                    ' to the citizen table'
                );
            END;

            CREATE TRIGGER IF NOT EXISTS adding_vehicle
            AFTER INSERT ON vehicle
            BEGIN
                INSERT INTO recoding_history(
                    user_id, trigger_messages
                )
                VALUES (
                    {user_id},
                    'adding ' || NEW.serial_number ||
                    ' to the vehicle table'
                );
            END;
        """)

        conn.commit()
        print("Triggers created successfully.")

    except (ValueError, sqlite3.Error) as error:
        conn.rollback()
        print(f"Trigger error: {error}")
        raise

def delete_message():
    c, conn = connect_db()
    try:
        print("not implemented yet")

    except sqlite3.Error as error:
        conn.rollback()
        print(f"Trigger error: {error}")
        raise

    finally:
        conn.commit()
        conn.close()

def update_message():
    c, conn = connect_db()
    try:
        print("not implemented yet")

    except sqlite3.Error as error:
        conn.rollback()
        print(f"Trigger error: {error}")
        raise

    finally:
        conn.commit()
        conn.close()

def search_message():
    c, conn = connect_db()
    try:
        print("not implemented yet")
    except sqlite3.Error as error:
       conn.rollback()
       print(f"Trigger error: {error}")
       raise
    finally:
        conn.commit()
        conn.close()
