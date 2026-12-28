import sqlite3
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def login_user(serial_number, access_code):
    if not serial_number or not access_code:
        print("Login failed: Empty credentials.")
        return False
    serial_number = serial_number.upper().strip()
    access_code = access_code.strip()
    try:
        c, conn = connect_db()
        c.execute('SELECT * FROM users WHERE serial_number = ? AND access_code = ?', (serial_number, access_code))
        user = c.fetchone()
        print(f"User fetched from database: {user}")
        if user:
            print("Login successful.")
            return True
        conn.close()
        print("Login failed.")
        return False
    
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        return False

    finally:
        if conn:
            conn.close()
            print("Database connection closed.")

def user():
    user_id = 1
    return user_id
def connect_db():
    conn = sqlite3.connect(r"C:\Users\aboub\Documents\programing\project\AtlasGuard-AI\database\atlasguard.sqlite")
    conn.execute("PRAGMA foreign_keys = ON;")
    print("Database connection opened.")
    return conn.cursor(), conn
