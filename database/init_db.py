import sqlite3
from database import log_in

user_id = log_in.user()

def connect_db():
    conn = sqlite3.connect('cityguard_database.db')
    c = conn.cursor()
    c.execute('PRAGMA foreign_keys = ON;')
    return c,conn
(c,conn)= connect_db()

def create_table(c, conn):
    c.executescript("""
        PRAGMA foreign_keys = ON;
        CREATE TABLE IF NOT EXISTS access (
            access_id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
            access_name VARCHAR(50) NOT NULL
        );
        CREATE TABLE IF NOT EXISTS role (
            role_id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
            role_name VARCHAR(50) NOT NULL
        );
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
            serial_number VARCHAR(13) NOT NULL UNIQUE,
            access_id INTEGER,
            role_id INTEGER,
            first_name VARCHAR(50),
            last_name VARCHAR(50),
            sex VARCHAR(1) NOT NULL CHECK (sex IN ('M', 'F')),
            CIN VARCHAR(8) NOT NULL UNIQUE,
            email VARCHAR(50) UNIQUE CHECK (email LIKE '%@%'),
            phone_number DECIMAL(10,0) UNIQUE,
            birth_date DATE CHECK (birth_date < CURRENT_TIMESTAMP),
            qr_code TEXT UNIQUE NOT NULL,
            photo_url TEXT UNIQUE,
            assigned_at DATE,
            role_assigned_at DATE,
            FOREIGN KEY (access_id) REFERENCES access(access_id) ON DELETE SET NULL,
            FOREIGN KEY (role_id) REFERENCES role(role_id) ON DELETE SET NULL
        );
        CREATE TABLE IF NOT EXISTS camera (
            camera_id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
            serial_number VARCHAR(13) NOT NULL UNIQUE,
            model_name TEXT,
            location_name TEXT,
            latitude REAL NOT NULL CHECK (latitude BETWEEN -90 AND 90),
            longitude REAL NOT NULL CHECK (longitude BETWEEN -180 AND 180),
            operational_status VARCHAR(50) NOT NULL DEFAULT 'active',
            stream_url TEXT UNIQUE NOT NULL
        );
        CREATE TABLE IF NOT EXISTS event (
            event_id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
            source_type VARCHAR(50) NOT NULL,
            event_name VARCHAR(50) NOT NULL,
            event_timestamp DATETIME NOT NULL CHECK (event_timestamp <= CURRENT_TIMESTAMP),
            confidence_score DECIMAL(3,2) CHECK (confidence_score BETWEEN 0 AND 1),
            review_status VARCHAR(50) DEFAULT 'pending',
            camera_id INTEGER,
            record_by_user_id INTEGER,
            recorded_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (camera_id) REFERENCES camera(camera_id) ON DELETE SET NULL,
            FOREIGN KEY (record_by_user_id) REFERENCES users(user_id) ON DELETE SET NULL
        );
        CREATE TABLE IF NOT EXISTS citizen (
            citizen_id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
            first_name VARCHAR(50) NOT NULL DEFAULT 'unknown',
            last_name VARCHAR(50) NOT NULL DEFAULT 'unknown',
            birth_date DATE CHECK (birth_date <= CURRENT_TIMESTAMP),
            sex VARCHAR(1) NOT NULL CHECK (sex IN ('M', 'F')),
            address VARCHAR(50) NOT NULL DEFAULT 'unknown',
            cin VARCHAR(8) NOT NULL UNIQUE,
            is_alive VARCHAR(1) CHECK (is_alive IN ('Y', 'N')),
            qr_code TEXT NOT NULL,
            administration_status VARCHAR(50) NOT NULL DEFAULT 'regular',
            phone_number VARCHAR(10) NOT NULL UNIQUE,
            email VARCHAR(50) NOT NULL UNIQUE CHECK (email LIKE '%@%')
        );
        CREATE TABLE IF NOT EXISTS vehicle (
            vehicle_id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,           plate_number VARCHAR(10) NOT NULL UNIQUE,
            serial_number VARCHAR(20) NOT NULL UNIQUE,
            citizen_id INTEGER,
            vehicle_type VARCHAR(20) NOT NULL DEFAULT 'unknown',
            brand VARCHAR(50) NOT NULL DEFAULT 'unknown',
            model VARCHAR(50) NOT NULL DEFAULT 'unknown',
            color VARCHAR(50) NOT NULL DEFAULT 'unknown',
            manufacture_year INTEGER DEFAULT NULL CHECK (manufacture_year >= 1900),
            ownership_start_date DATE,
            ownership_end_date DATE,
            decommission_date DATE,
            FOREIGN KEY (citizen_id) REFERENCES citizen(citizen_id) ON DELETE SET NULL
        );
        CREATE TABLE IF NOT EXISTS security_case (
            case_id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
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
    conn.commit()

def insert_data(c,conn,user_id):
    print("---Starting insert data---\n"
          "Supported insert types:\n"
          "single record, multiple records, or a file.\n")
    c.executescript(f"""
    CREATE TRIGGER IF NOT EXISTS adding_access
    AFTER INSERT ON access
    BEGIN
    INSERT INTO recoding_history(user_id, trigger_messages) VALUES ({user_id}, 'adding ' || New.access_name || ' to the access table');
    END;
    CREATE TRIGGER IF NOT EXISTS adding_role
    AFTER INSERT ON role
    BEGIN
    INSERT INTO recoding_history(user_id, trigger_messages) VALUES ({user_id}, 'adding ' || New.role_name || ' to the role table');
    END;
    PRAGMA foreign_keys = OFF;
    """)
    while True:
        try:
            inserting_type = int(input("What is the way you want to insert data with it?\n"
                                       "1. Single record.\n"
                                       "2. Multiple records.\n"
                                       "3. File.\n"
                                       "0. Exit.\n"
                                       "Enter the number of your choice: "))
            if inserting_type == 0:
                break
            if inserting_type == 1:
                while True:
                    try:
                        record_type = int(input("What is the record you want to insert?\n"
                                       "1. Record access level.\n"
                                       "2. Record operation role.\n"
                                       "3. Record system user.\n"
                                       "4. Record surveillance camera.\n"
                                       "5. Record system event.\n"
                                       "6. Record citizen.\n"
                                       "7. Record vehicle.\n"
                                       "8. Record security case.\n"
                                       "9. Record target tracking log.\n"
                                       "10. Record case event link.\n"
                                       "0. Exit.\n"))
                        if record_type == 0:
                            break
                        if record_type == 1:
                            access_name = input("What is the name of the access level you want to add?\n\t")
                            print("Recording ...")
                            c.execute('INSERT INTO access(access_name) VALUES (?);', (access_name,))
                            print("The access level added.\n")
                        if record_type == 2:
                            role_name = input("What is the new role you want to add?\n\t")
                            print("Recording ...")
                            c.execute('INSERT INTO role(role_name) VALUES (?);', (role_name,))
                            print("The new role added.\n")
                    except ValueError:
                        print("Invalid input. Please try again.\n")
        except ValueError:
            print("Please enter a valid input.")
    conn.commit()

def disconnect(conn):
    conn.close()