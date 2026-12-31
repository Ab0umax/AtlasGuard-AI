import sqlite3
import backup

# CONNECT DATABASE
def connect():
    conn = sqlite3.connect("atlasguard.sqlite")
    conn.execute("PRAGMA foreign_keys = ON;")
    print("Database connection opened.")
    backup.back_up()
    return conn.cursor(), conn


# DISCONNECT DATABASE
def disconnect(conn):
    if conn is not None:
        conn.close()
        print("Database connection closed.")