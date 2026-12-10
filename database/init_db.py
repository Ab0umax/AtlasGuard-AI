import sqlite3
import log_in
import  json
from utils import serial_generator
from utils import qr_generator

def connect_db():
    conn = sqlite3.connect('cityguard_database.db')
    c = conn.cursor()
    c.execute('PRAGMA foreign_keys = ON;')
    return c,conn

def create_table():
    (c,conn) = connect_db()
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
            phone_number VARCHAR(10) UNIQUE,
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

def insert_data(c,conn):
    print("---Starting insert data---\n"
          "Supported insert types:\n"
          "single record, multiple records, or a file.\n")
    user_id = log_in.user()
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
            elif inserting_type == 1:
                while True:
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
                    elif record_type == 1:
                        access_name = input("What is the name of the access level you want to add?\n\t")
                        print("Recording ...")
                        c.execute('INSERT INTO access(access_name) VALUES (?);', (access_name,))
                        print("The access level added.\n")
                    elif record_type == 2:
                        role_name = input("What is the new role you want to add?\n\t")
                        print("Recording ...")
                        c.execute('INSERT INTO role(role_name) VALUES (?);', (role_name,))
                        print("The new role added.\n")
                    elif record_type == 3:
                        while True:
                            while True:
                                u_access_id =int(input("What is the new user\'s access ID?\n\t"))
                                c.execute('SELECT access_name FROM access WHERE access_id = (?);', (u_access_id,))
                                rows = c.fetchone()
                                u_access_name = rows[0]
                                if rows is not None:
                                    break
                                else:
                                    print("Access ID not found.\n"
                                           "Try again.\n")
                                    continue
                            print("creating the user\'s serial number ...")
                            while True:
                                u_serial_number = serial_generator.u_serial_number(u_access_name,u_access_id)
                                c.execute('SELECT * FROM users WHERE serial_number = (?);', (u_serial_number,))
                                rows = c.fetchone()
                                if rows is None:
                                    break
                                else:
                                    continue
                            while True:
                                u_role_id =input("What is the new user\'s role?\n\t")
                                c.execute('SELECT role_name FROM role WHERE role_id = (?);', (u_role_id,))
                                rows = c.fetchone()
                                u_role_name = rows[0]
                                if rows is not None:
                                   break
                                else:
                                    print("Role ID not found.\n"
                                          "Try again.\n")
                                    continue
                            u_first_name =input("What is the new user\'s first name?\n\t")
                            u_last_name =input("What is the new user\'s last name?\n\t")
                            while True :
                                u_sex =input("What is the new user\'s gender (Male \'M\' or Female \'F\')?\n\t").upper()
                                if u_sex in ("M","F"):
                                    break
                                else:
                                    print("Gender not recognized please use \'M\' for the Male and \'F\' for Fame.\n")
                                    continue
                            while True:
                                u_cin =input("What is the new user's CIN?\n\t")
                                c.execute('SELECT * FROM users WHERE CIN = (?);', (u_cin,))
                                rows = c.fetchone()
                                if rows is None:
                                    break
                                else:
                                    print("This CIN registered for another user.\n"
                                           "Try again.\n")
                                    continue
                            while True:
                                u_email = input("What is the new user's email?\n\t")
                                c.execute('SELECT * FROM users WHERE email = (?);', (u_email,))
                                if rows is None:
                                    break
                                else:
                                    print("This e-mail registered for another user.\n"
                                           "Try again.\n")
                                    continue
                            while True:
                                u_phone_number =input("What is the new user's phone number?\n\t")
                                c.execute('SELECT * FROM users WHERE phone_number = (?);', (u_phone_number,))
                                rows = c.fetchone()
                                if rows is None:
                                    break
                                else:
                                    print("This phone number registered for another user.\n"
                                           "Try again.\n")
                                    continue
                            u_birth_date = input("What is the new user\'s birth date?(use yyyy-mm-dd forme)\n\t")
                            while True:
                                u_photo_url =input("What is the new user's photo URL?\n\t")
                                c.execute('SELECT * FROM users WHERE photo_url = (?);', (u_photo_url,))
                                rows = c.fetchone()
                                if rows is None:
                                    break
                                else:
                                    print("This photo registered for another user.\n"
                                           "Try again.\n")
                                    continue
                            u_assigned_at =input("What is the new user\'s assigned date?(use yyyy-mm-dd forme)\t")
                            u_role_assigned_at = input("What is the new user's role assigned date?(use yyyy-mm-dd forme)\n\t")
                            print("Creating the user\'s QR code...")
                            u_qr_code = qr_generator.u_qr_generator(u_serial_number,u_access_name,u_role_name,u_first_name,u_last_name,
                                        u_sex,u_cin,u_email,u_phone_number,u_birth_date,u_photo_url,u_assigned_at,u_role_assigned_at)
                            new_user = (u_serial_number,u_access_id,u_role_id,u_first_name,u_last_name,
                                        u_sex,u_cin,u_email,u_phone_number,u_birth_date,u_qr_code,u_photo_url,u_assigned_at,u_role_assigned_at)
                            print("Recording ...")
                            c.execute('INSERT INTO users(serial_number,access_id,role_id,first_name,last_name,sex,CIN,email,phone_number,birth_date,qr_code,photo_url,assigned_at,role_assigned_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?);', new_user)
                            print("The new user added.\n")
        except ValueError:
            print("Please enter a valid input.")
    conn.commit()

def disconnect(conn):
    conn.close()