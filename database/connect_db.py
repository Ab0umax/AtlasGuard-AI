import sqlite3

# CONNECT DATABASE
def connect():
    conn = sqlite3.connect("database/atlasguard.sqlite")
    conn.execute("PRAGMA foreign_keys = ON;")
    print("Database connection opened.")
    return conn.cursor(), conn


# DISCONNECT DATABASE
def disconnect(conn):
    if conn is not None:
        conn.close()
        print("Database connection closed.")