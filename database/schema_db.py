import sqlite3
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import connect_db as db

def create_basec_table():
    c, conn = db.connect()

    try:
        c.executescript("""
            CREATE TABLE IF NOT EXISTS access (
                access_id INTEGER PRIMARY KEY AUTOINCREMENT,
                access_name VARCHAR(50) NOT NULL
            );

            CREATE TABLE IF NOT EXISTS role (
                role_id INTEGER PRIMARY KEY AUTOINCREMENT,
                role_name VARCHAR(50) NOT NULL
            );
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                serial_number VARCHAR(13) NOT NULL UNIQUE,
                access_code VARCHAR(20) NOT NULL,
                access_id INTEGER,
                role_id INTEGER,
                first_name VARCHAR(50),
                last_name VARCHAR(50),
                sex VARCHAR(1) NOT NULL CHECK (sex IN ('M', 'F')),
                CIN VARCHAR(8) NOT NULL UNIQUE,
                email VARCHAR(50) UNIQUE CHECK (email LIKE '%@%'),
                phone_number VARCHAR(10) UNIQUE,
                birth_date DATE CHECK (birth_date < CURRENT_TIMESTAMP),
                qr_code TEXT UNIQUE NOT NULL,
                photo_url TEXT UNIQUE,
                assigned_at DATE,
                role_assigned_at DATE,
                FOREIGN KEY (access_id)
                    REFERENCES access(access_id) ON DELETE SET NULL,
                FOREIGN KEY (role_id)
                    REFERENCES role(role_id) ON DELETE SET NULL
            );

            CREATE TABLE IF NOT EXISTS camera (
                camera_id INTEGER PRIMARY KEY AUTOINCREMENT,
                serial_number VARCHAR(13) NOT NULL UNIQUE,
                model_name TEXT,
                location_name TEXT,
                latitude REAL NOT NULL
                    CHECK (latitude BETWEEN -90 AND 90),
                longitude REAL NOT NULL
                    CHECK (longitude BETWEEN -180 AND 180),
                operational_status VARCHAR(50) NOT NULL
                    DEFAULT 'active',
                stream_url TEXT UNIQUE NOT NULL
            );

            CREATE TABLE IF NOT EXISTS event (
                event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_type VARCHAR(50) NOT NULL,
                event_name VARCHAR(50) NOT NULL,
                event_timestamp DATETIME NOT NULL
                    CHECK (event_timestamp <= CURRENT_TIMESTAMP),
                confidence_score DECIMAL(3,2)
                    CHECK (confidence_score BETWEEN 0 AND 1),
                review_status VARCHAR(50) DEFAULT 'pending',
                camera_id INTEGER,
                record_by_user_id INTEGER,
                recorded_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (camera_id)
                    REFERENCES camera(camera_id) ON DELETE SET NULL,
                FOREIGN KEY (record_by_user_id)
                    REFERENCES users(user_id) ON DELETE SET NULL
            );

            CREATE TABLE IF NOT EXISTS citizen (
                citizen_id INTEGER PRIMARY KEY AUTOINCREMENT,
                first_name VARCHAR(50) NOT NULL DEFAULT 'unknown',
                last_name VARCHAR(50) NOT NULL DEFAULT 'unknown',
                birth_date DATE CHECK (birth_date <= CURRENT_TIMESTAMP),
                sex VARCHAR(1) NOT NULL CHECK (sex IN ('M', 'F')),
                address VARCHAR(50) NOT NULL DEFAULT 'unknown',
                cin VARCHAR(8) NOT NULL UNIQUE,
                is_alive VARCHAR(1) CHECK (is_alive IN ('Y', 'N','U')),
                qr_code TEXT NOT NULL,
                administration_status VARCHAR(50) NOT NULL
                    DEFAULT 'regular',
                phone_number VARCHAR(10) NOT NULL UNIQUE,
                email VARCHAR(50) NOT NULL UNIQUE
                    CHECK (email LIKE '%@%')
            );

            CREATE TABLE IF NOT EXISTS vehicle (
                vehicle_id INTEGER PRIMARY KEY AUTOINCREMENT,
                plate_number VARCHAR(10) NOT NULL UNIQUE,
                serial_number VARCHAR(20) NOT NULL UNIQUE,
                citizen_id INTEGER,
                vehicle_type VARCHAR(20) NOT NULL DEFAULT 'unknown',
                brand VARCHAR(50) NOT NULL DEFAULT 'unknown',
                model VARCHAR(50) NOT NULL DEFAULT 'unknown',
                color VARCHAR(50) NOT NULL DEFAULT 'unknown',
                manufacture_year INTEGER DEFAULT NULL
                    CHECK (manufacture_year >= 1900),
                ownership_start_date DATE,
                ownership_end_date DATE,
                decommission_date DATE,
                FOREIGN KEY (citizen_id)
                    REFERENCES citizen(citizen_id) ON DELETE SET NULL
            );

            CREATE TABLE IF NOT EXISTS security_case (
                case_id INTEGER PRIMARY KEY AUTOINCREMENT,
                target_type VARCHAR(50) NOT NULL,
                citizen_id INTEGER,
                vehicle_id INTEGER,
                target_name VARCHAR(50),
                case_description TEXT,
                last_known_location TEXT,
                predicted_zone TEXT,
                case_status VARCHAR(50) NOT NULL DEFAULT 'active',
                FOREIGN KEY (citizen_id) REFERENCES citizen(citizen_id),
                FOREIGN KEY (vehicle_id) REFERENCES vehicle(vehicle_id)
            );

            CREATE TABLE IF NOT EXISTS target_log (
                case_id INTEGER NOT NULL,
                sequence_number INTEGER NOT NULL,
                logged_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                location VARCHAR(50) NOT NULL DEFAULT 'unknown',
                predicted_zone VARCHAR(50) NOT NULL DEFAULT 'unknown',
                observation_note TEXT,
                PRIMARY KEY (case_id, sequence_number),
                FOREIGN KEY (case_id) REFERENCES security_case(case_id)
            );

            CREATE TABLE IF NOT EXISTS case_event (
                case_id INTEGER NOT NULL,
                event_id INTEGER NOT NULL,
                linked_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                relevance_note TEXT,
                PRIMARY KEY (case_id, event_id),
                FOREIGN KEY (case_id) REFERENCES security_case(case_id),
                FOREIGN KEY (event_id) REFERENCES event(event_id)
            );

            CREATE TABLE IF NOT EXISTS recoding_history (
                user_id INTEGER,
                trigger_messages TEXT,
                recording_date DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            );
        """)
        print("Database tables created successfully.")

    except sqlite3.Error as error:
        conn.rollback()
        print(f"Database error: {error}")
        raise

    finally:
        conn.commit()
        db.disconnect(conn)

def if_table_exist(c,table_name):
    while True:
        try:
            c.execute(f'SELECT 1 FROM {table_name}')
            is_exist =c.fetchone
            if is_exist is not None:
                return False
        except sqlite3.OperationalError:
            return True
        except Exception as e:
            print(e)

def create_new_tables():
    c, conn = db.connect()
    while True:
        try:
            table_name = input("Table name ?\nEnter 0 to exit.\n\t").strip().lower()
            if table_name == "0":
                break
            is_avalibale = if_table_exist(c,table_name)
            if is_avalibale:
                i = 1
                rows = ""
                while True :
                    row_name = input(f"Enter row\'s name number:{i}\n\t")
                    row_value = input("Enter row\'s type data.\n\t")
                    row_key = input("Enter row\'s key value.\n"
                                    "p. PRIMARY KEY\n"
                                    "any butune. don't have\n\t").upper()
                    if row_key == "P":
                        row_key = "PRIMARY KEY"
                    else:
                        row_key = ""
                    row = f"\t{row_name} {row_value} {row_key}"
                    ctn = input("for add a other row type (y)").upper()
                    if  ctn == "Y":
                        i = i+ 1
                        rows = rows + row + ",\n"
                        print(rows)
                        continue
                    else:
                        rows = rows + row
                        break
                c.executescript(f"""
                CREATE TABLE {table_name} (
                {rows}
                );
                """)
            elif is_avalibale == False:
                print(f"That table name \"{table_name}\" taking try other one.")
                continue
        except sqlite3.Error as error:
            conn.rollback()
            print(f"Database error: {error}")
            raise
        finally:
            conn.commit()
    db.disconnect(conn)

def delete_tables():
    c, conn = db.connect()
    while True:
        try:
            table_name = input("Table name ?\nEnter 0 to exit.\n\t").strip().lower()
            if table_name == "0":
                break
            if  if_table_exist(c,table_name) == False:
                c.executescript(f"""
                DROP TABLE {table_name};
                """)
                print("deleting table succsus.")
                continue
            else:
                print(f"The table \"{table_name}\" not fonded.")
                continue
        except sqlite3.Error as error:
            conn.rollback()
            print(f"Database error: {error}")
            raise
        finally:
            conn.commit()
    db.disconnect(conn)
            

def reset_database():
    c, conn = db.connect()
    try:
        print("not implemented yet")
    except sqlite3.Error as error:
        conn.rollback()
        print(f"Database error: {error}")
        raise
    finally:
        conn.commit()
    db.disconnect(conn)

reset_database()