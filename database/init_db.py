import sqlite3
from datetime import date
import json
import log_in
from utils import qr_generator
from utils import serial_generator


def connect_db():
    conn = sqlite3.connect("cityguard_database.db")
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn.cursor(), conn

# CREATE DATABASE TABLES
def create_table():
    c, conn = connect_db()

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

        conn.commit()
        print("Database tables created successfully.")

    except sqlite3.Error as error:
        conn.rollback()
        print(f"Database error: {error}")
        raise

    finally:
        conn.close()


#Make sure the current user exists.
def is_user_exists():
    c, conn = connect_db()
    user_id = log_in.user()
    c.execute(
        "SELECT user_id FROM users WHERE user_id = ?",
        (user_id,)
    )
    if c.fetchone() is None:
        raise ValueError("Logged-in user does not exist in database.")
    else:
        return user_id


# CREATE TRIGGERS
def create_trigger():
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


# GENERAL INPUT HELPERS
def ask_about_gendr(object_name):
    while True:
        gender = input(
            f"What is the new {object_name}'s gender "
            "(Male 'M' or Female 'F')?\n\t"
        ).strip().upper()

        if gender in ("M", "F"):
            return gender
        else:
            print("Please enter M or F.")


def ask_date(message, optional=True):

    while True:
        value = input(message).strip()

        if not value and optional:
            return None

        try:
            parsed_date = date.fromisoformat(value)

            if parsed_date.isoformat() != value:
                raise ValueError
            else:
                return value

        except ValueError:
            print("Invalid date. Use YYYY-MM-DD.")


def ask_integer(message, optional=False):
    while True:
        try:
            value = int(input(message).strip())

            if optional and not value:
                return None
            else:
              return value
        except ValueError:
            print("Please enter a valid integer.")


def ask_float(message,optional=False):
    while True:
        try:
            value = float(input(message).strip())

            if not value and optional:
                return None
            else:
                return value
        except ValueError:
            print("Please enter a valid number.")


def ask_unique(c, table, column, message):

    while True:
        value = input(message).strip()

        if not value:
            print("This field can\'t be empty.")
            continue

        c.execute(
            f"SELECT 1 FROM {table} WHERE {column} = ? LIMIT 1",
            (value,)
        )

        if c.fetchone() is None:
            return value
        else:
            print("This value is already registered. Try again.")


def get_existing_name(c, table, id_column, name_column, message):

    while True:
        record_id = ask_integer(message)

        c.execute(
            f"SELECT {name_column} FROM {table} "
            f"WHERE {id_column} = ?",
            (record_id,)
        )

        row = c.fetchone()

        if row is not None:
            return record_id, row[0]

        print("ID not found. Please try again.")


# USER INSERTION
def insert_user(c):
    u_access_id, u_access_name = get_existing_name(
        c,
        "access",
        "access_id",
        "access_name",
        "What is the new user's access ID?\n\t"
    )
    u_role_id, u_role_name = get_existing_name(
        c,
        "role",
        "role_id",
        "role_name",
        "What is the new user's role ID?\n\t"
    )

    u_first_name = input("First name:\n\t").strip().lower()
    u_last_name = input("Last name:\n\t").strip().lower()

    u_sex = ask_about_gendr("user")

    u_cin = ask_unique(
        c, "users", "CIN", "CIN:\n\t"
    )

    u_email = ask_unique(
        c, "users", "email", "Email:\n\t"
    )

    u_phone_number = ask_unique(
        c, "users", "phone_number", "Phone number:\n\t"
    )
    u_birth_date = ask_date(
        "Birth date (YYYY-MM-DD):\n\t"
    )

    u_photo_url = ask_unique(
        c, "users", "photo_url", "Photo URL:\n\t"
    )

    u_assigned_at = ask_date(
        "Assigned date (YYYY-MM-DD):\n\t"
    )

    u_role_assigned_at = ask_date(
        "Role assigned date (YYYY-MM-DD):\n\t"
    )

    # Generate a unique serial number.
    while True:
        u_serial_number = serial_generator.u_serial_number(
            u_access_name,
            u_access_id
        )

        c.execute(
            "SELECT 1 FROM users WHERE serial_number = ?",
            (u_serial_number,)
        )

        if c.fetchone() is None:
            break

    print("Creating user's QR code...")

    u_qr_code = qr_generator.u_qr_generator(
        u_serial_number,
        u_access_name,
        u_role_name,
        u_first_name,
        u_last_name,
        u_sex,
        u_cin,
        u_email,
        u_phone_number,
        u_birth_date,
        u_photo_url,
        u_assigned_at,
        u_role_assigned_at
    )

    c.execute("""
        INSERT INTO users (
            serial_number,
            access_id,
            role_id,
            first_name,
            last_name,
            sex,
            CIN,
            email,
            phone_number,
            birth_date,
            qr_code,
            photo_url,
            assigned_at,
            role_assigned_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        u_serial_number,
        u_access_id,
        u_role_id,
        u_first_name,
        u_last_name,
        u_sex,
        u_cin,
        u_email,
        u_phone_number,
        u_birth_date,
        u_qr_code,
        u_photo_url,
        u_assigned_at,
        u_role_assigned_at)
        )

    print("User added successfully.")


# CAMERA INSERTION
def insert_camera(c):

    c_model_name = input(
        "Camera model name:\n\t"
    ).strip().lower()

    while True:
        c_latitude = ask_float("Camera latitude:\n\t")

        if not (-90 <= c_latitude <= 90):
            print("Latitude must be between -90 and 90.")
            continue

        c_longitude = ask_float("Camera longitude:\n\t")

        if not (-180 <= c_longitude <= 180):
            print("Longitude must be between -180 and 180.")
            continue

        c.execute("""
            SELECT 1 FROM camera
            WHERE latitude = ? AND longitude = ?
        """, (c_latitude, c_longitude))

        if c.fetchone() is None:
            break
        else:
            print("This location is already registered.")

    c_location_name = input(
        "Camera location name:\n\t"
    ).strip().lower()

    # Generate a unique serial number.
    while True:
        c_serial_number = serial_generator.c_serial_number(
            c_model_name,
            c_latitude,
            c_longitude
        )

        c.execute(
            "SELECT 1 FROM camera WHERE serial_number = ?",
            (c_serial_number,)
        )

        if c.fetchone() is None:
            break

    valid_statuses = (
        "active",
        "inactive",
        "maintenance",
        "offline",
        "retired"
    )

    while True:
        c_operation_status = input(
            "Camera operational status:\n"
            "active, inactive, maintenance, offline, retired\n\t"
        ).strip().lower()

        if c_operation_status in valid_statuses:
            break
        else:
            print("Invalid status. Please try again.")

    c_stream_url = ask_unique(
        c, "camera", "stream_url", "Camera stream URL:\n\t"
    )

    c.execute("""
        INSERT INTO camera (
            serial_number,
            model_name,
            location_name,
            latitude,
            longitude,
            operational_status,
            stream_url
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        c_serial_number,
        c_model_name,
        c_location_name,
        c_latitude,
        c_longitude,
        c_operation_status,
        c_stream_url
    ))

    print("Camera added successfully.")


# CITIZEN INSERTION
def insert_citizen(c):

    ct_first_name = input(
        "Citizen first name:\n\t"
    ).strip().lower()

    ct_last_name = input(
        "Citizen last name:\n\t"
    ).strip().lower()

    ct_birth_date = ask_date(
        "Citizen birth date (YYYY-MM-DD):\n\t"
    )

    ct_sex = ask_about_gendr("citizen")

    ct_address = input(
        "Citizen address:\n\t"
    ).strip()

    ct_cin = ask_unique(
        c, "citizen", "cin", "Citizen CIN:\n\t"
    )

    while True:
        ct_is_alive = input(
            "Is the citizen alive? (Y/N/U):\n\t"
        ).strip().upper()

        if ct_is_alive in ("Y","N"):
            break
        elif ct_is_alive == "U":
            # Unknown is represented by SQL NULL.
            ct_is_alive = None
            break
        else:
            print("Please enter Y, N or U.")

        administration_status = ("active", "inactive", "under_review", "flagged", "suspended", "archived")
    while True:
        ct_administration_status = input(
            "Citizen administration status:\n"
            "active, inactive, under_review, flagged, suspended, archived\n\t"
        ).strip().lower()
        if ct_administration_status in administration_status:
            break
        else:
            print("Invalid status. Please try again.")

    ct_phone_number = ask_unique(
        c, "citizen", "phone_number", "Citizen phone number:\n\t"
    )

    ct_email = ask_unique(
        c, "citizen", "email", "Citizen email:\n\t"
    )

    print("Creating citizen QR code...")

    ct_qr_code = qr_generator.ct_qr_generator(
        ct_first_name,
        ct_last_name,
        ct_birth_date,
        ct_sex,
        ct_address,
        ct_cin,
        ct_is_alive,
        ct_phone_number,
        ct_email
    )

    c.execute("""
        INSERT INTO citizen (
            first_name,
            last_name,
            birth_date,
            sex,
            address,
            cin,
            is_alive,
            qr_code,
            administration_status,
            phone_number,
            email
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        ct_first_name,
        ct_last_name,
        ct_birth_date,
        ct_sex,
        ct_address,
        ct_cin,
        ct_is_alive,
        ct_qr_code,
        ct_administration_status,
        ct_phone_number,
        ct_email
    ))

    print("Citizen added successfully.")


# VEHICLE INSERTION
def insert_vehicle(c):

    v_plate_number = ask_unique(
        c, "vehicle", "plate_number", "Vehicle plate number:\n\t"
    )

    while True:
        v_citizen_id = ask_integer(
            "Citizen ID (enter 0 if no owner):\n\t"
        )

        if v_citizen_id == 0:
            v_citizen_id = None
            break

        c.execute(
            "SELECT 1 FROM citizen WHERE citizen_id = ?",
            (v_citizen_id,)
        )

        if c.fetchone() is not None:
            break

        print("Citizen ID not found. Try again.")

    v_vehicle_type = input(
        "Vehicle type:\n\t"
    ).strip()

    v_brand_name = input(
        "Vehicle brand:\n\t"
    ).strip()

    v_model = input(
        "Vehicle model:\n\t"
    ).strip()

    v_color = input(
        "Vehicle color:\n\t"
    ).strip()

    while True:
        v_manufacture_year = ask_integer(
            "Vehicle manufacture year (leave empty if unknown):\n\t",
            optional=True
        )

        if v_manufacture_year is None or v_manufacture_year >= 1900:
            break

        print("Manufacture year must be at least 1900.")

    v_ownership_start_date = ask_date(
        "Ownership start date (YYYY-MM-DD):\n\t"
    )

    v_ownership_end_date = ask_date(
        "Ownership end date (YYYY-MM-DD):\n\t"
    )

    v_decommission_date = ask_date(
        "Decommission date (YYYY-MM-DD):\n\t"
    )

    # Generate a unique serial number.
    while True:
        v_serial_number = serial_generator.v_serial_number(v_brand_name,v_model,v_color)

        c.execute(
            "SELECT 1 FROM vehicle WHERE serial_number = ?",
            (v_serial_number,)
        )

        if c.fetchone() is None:
            break

    # Exactly 11 columns and 11 values.
    c.execute("""
        INSERT INTO vehicle (
            plate_number,
            serial_number,
            citizen_id,
            vehicle_type,
            brand,
            model,
            color,
            manufacture_year,
            ownership_start_date,
            ownership_end_date,
            decommission_date
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        v_plate_number,
        v_serial_number,
        v_citizen_id,
        v_vehicle_type,
        v_brand_name,
        v_model,
        v_color,
        v_manufacture_year,
        v_ownership_start_date,
        v_ownership_end_date,
        v_decommission_date
    ))

    print("Vehicle added successfully.")


# RECORD TYPE DISPATCHER
RECORD_TYPES = {
    1: ("system user", insert_user,"users"),
    2: ("surveillance camera", insert_camera,"camera"),
    3: ("citizen", insert_citizen,"citizen"),
    4: ("vehicle", insert_vehicle,"vehicle")
}


def select_record_type():

    while True:
        try:
            record_type = int(input(
                "\nWhat record do you want to insert?\n"
                "1. System user.\n"
                "2. Surveillance camera.\n"
                "3. Citizen.\n"
                "4. Vehicle.\n"
                "0. Back.\n"
                "Choice: "
            ))

            if record_type == 0:
                return None

            elif record_type in RECORD_TYPES:
                return record_type
            else:
                print("Invalid record type.")

        except ValueError:
            print("Please enter a valid number.")


# SINGLE RECORD INSERTION
def insert_single_record(c, conn, record_type):

    record_name, insert_function, table_name = RECORD_TYPES[record_type]

    try:
        insert_function(c)
        conn.commit()

        print(f"{record_name.capitalize()} saved successfully.")

    except (sqlite3.Error, ValueError) as error:
        conn.rollback()
        print(f"Could not save record: {error}")


# MULTIPLE RECORDS INSERTION
def insert_multiple_records(c, conn, record_type):

    rerecord_name, insert_function, table_name = RECORD_TYPES[record_type]

    while True:
        try:
            h_many = int(input(
                f"How many {record_name} records do you want to insert?\n\t"
            ))

            if h_many <= 0:
                print("Enter a number greater than zero.")
                continue
            else:
                break

        except ValueError:
            print("Please enter a valid integer.")

    x_many = 0

    while x_many < h_many:

        print(
            f"\nInserting {record_name}: "
            f"{x_many + 1}/{h_many}"
        )

        try:
            insert_function(c)

            conn.commit()

            # Increment only after a successful insertion.
            x_many += 1

        except (sqlite3.Error, ValueError) as error:

            conn.rollback()

            print(f"Could not save record: {error}")
            print("Please try this record again.")


#FILE RECORDS INSERTION
def insert_file(c,conn, record_type):

    record_name, insert_function , table_name= RECORD_TYPES[record_type]

    while True:
        try:
            file_path = input(f"Enter the file path for {record_name}:  \n\t").strip()
            access_columns = {
                "vehicle": (
                    ("serial_number","vehicle_id"),
                    "plate_number"
                ),
                "citizen": (
                    ("citizen_id","serial_number", "qr_code"),
                    "cin"
                ),
                "users": (
                    ("user_id","serial_number", "qr_code"),
                    "CIN"
                ),
                "camera": (
                    ("camera_id","serial_number", "qr_code"),
                    ("latitude", "longitude","stream_url")
                )
            }
            not_allowed_columns, should_columns = access_columns[table_name]
            if not file_path:
                print("Please enter a valid file path.")
                continue
            else:
                with open(file_path, "r", encoding="utf-8") as file:
                    ufile = json.load(file)

                if not isinstance(ufile, list):
                    print("Please enter a file like in the template.")
                    continue

                tfu_mbr = len(ufile)
                fu_nbr = 0

                c.execute(f"PRAGMA table_info({table_name})")
                table_info = c.fetchall()
                table_columns = {row[1] for row in table_info}
                schema_required = tuple(
                    row[1] for row in table_info
                    if row[3] and row[4] is None and not row[5]
                    and row[1] not in not_allowed_columns
                )
                required = (should_columns,) if isinstance(should_columns, str) else should_columns
                required = tuple(dict.fromkeys(required + schema_required))

                for line in ufile:
                    q = 0

                    if not isinstance(line, dict):
                        print("Please enter a file like in the template.")
                        continue

                    if any(col not in line for col in required):
                        print(f"Missing required column(s): {required}")
                        continue

                    if any(key in not_allowed_columns for key in line):
                        print("Unsupported column found.")
                        continue

                    if any(key not in table_columns for key in line):
                        print("Unsupported column found.")
                        continue

                    cols = ", ".join(line.keys())
                    placeholder = ", ".join("?" for _ in line)
                    value = list(line.values())

                    try:
                        if table_name == "users":
                            user_id = is_user_exists()
                            c.execute(
                                'SELECT access_id,role_id FROM users WHERE user_id = ?',
                                (user_id,)
                            )
                            user_row = c.fetchone()
                            if user_row is None:
                                raise ValueError("Logged-in user does not exist in database.")

                            u_access_id, u_role_id = user_row
                            c.execute(
                                'SELECT access_name FROM access WHERE access_id = ?',
                                (u_access_id,)
                            )
                            row = c.fetchone()
                            u_access_name = row[0] if row else None

                            c.execute(
                                'SELECT role_name FROM role WHERE role_id = ?',
                                (u_role_id,)
                            )
                            row = c.fetchone()
                            u_role_name = row[0] if row else None

                            if "access_id" not in line:
                                value.append(u_access_id)
                                cols = cols + ", access_id"
                                placeholder = placeholder + ", ?"
                            else:
                                value[list(line.keys()).index("access_id")] = u_access_id

                            if "role_id" not in line:
                                value.append(u_role_id)
                                cols = cols + ", role_id"
                                placeholder = placeholder + ", ?"
                            else:
                                value[list(line.keys()).index("role_id")] = u_role_id

                            while True:
                                u_serial_number = serial_generator.u_serial_number(
                                    u_access_name,
                                    u_access_id
                                )
                                c.execute(
                                    f"SELECT 1 FROM {table_name} WHERE serial_number = ?",
                                    (u_serial_number,)
                                )
                                if c.fetchone() is None:
                                    value.append(u_serial_number)
                                    cols = cols + ", serial_number"
                                    placeholder = placeholder + ", ?"
                                    break

                            print("Creating user's QR code...")
                            u_first_name = line.get("first_name")
                            u_last_name = line.get("last_name")
                            u_sex = str(line.get("sex")).strip().upper()
                            if "sex" in line:
                                value[list(line.keys()).index("sex")] = u_sex
                            u_cin = line.get("CIN")
                            u_email = line.get("email")
                            u_phone_number = line.get("phone_number")
                            u_birth_date = line.get("birth_date")
                            u_photo_url = line.get("photo_url")
                            u_assigned_at = line.get("assigned_at")
                            u_role_assigned_at = line.get("role_assigned_at")

                            u_qr_code = qr_generator.u_qr_generator(
                                u_serial_number,
                                u_access_name,
                                u_role_name,
                                u_first_name,
                                u_last_name,
                                u_sex,
                                u_cin,
                                u_email,
                                u_phone_number,
                                u_birth_date,
                                u_photo_url,
                                u_assigned_at,
                                u_role_assigned_at
                            )
                            value.append(u_qr_code)
                            cols = cols + ", qr_code"
                            placeholder = placeholder + ", ?"

                        elif table_name == "citizen":
                            ct_first_name = line.get("first_name", "unknown")
                            ct_last_name = line.get("last_name", "unknown")
                            ct_birth_date = line.get("birth_date")
                            ct_sex = str(line.get("sex")).strip().upper()
                            ct_address = line.get("address", "unknown")

                            if ct_first_name is None:
                                ct_first_name = "unknown"
                                if "first_name" in line:
                                    value[list(line.keys()).index("first_name")] = ct_first_name
                            if ct_last_name is None:
                                ct_last_name = "unknown"
                                if "last_name" in line:
                                    value[list(line.keys()).index("last_name")] = ct_last_name
                            if ct_address is None:
                                ct_address = "unknown"
                                if "address" in line:
                                    value[list(line.keys()).index("address")] = ct_address
                            ct_cin = line.get("cin")
                            ct_is_alive = line.get("is_alive")
                            ct_phone_number = line.get("phone_number")
                            ct_email = line.get("email")

                            if ct_is_alive is not None:
                                ct_is_alive = str(ct_is_alive).strip().upper()
                                if ct_is_alive == "U":
                                    ct_is_alive = None
                                if "is_alive" in line:
                                    value[list(line.keys()).index("is_alive")] = ct_is_alive

                            if "sex" in line:
                                value[list(line.keys()).index("sex")] = ct_sex

                            c.execute('SELECT 1 FROM citizen WHERE cin = ?', (ct_cin,))
                            if c.fetchone() is not None:
                                q = 4
                                print('the cin used')

                            if q == 0:
                                c.execute('SELECT 1 FROM citizen WHERE email = ?', (ct_email,))
                                if c.fetchone() is not None:
                                    q = 4
                                    print('the email used')

                            if q == 0:
                                c.execute('SELECT 1 FROM citizen WHERE phone_number = ?', (ct_phone_number,))
                                if c.fetchone() is not None:
                                    q = 4
                                    print('the phone number used')

                            if q == 0:
                                print("Creating citizen QR code...")
                                ct_qr_code = qr_generator.ct_qr_generator(
                                    ct_first_name,
                                    ct_last_name,
                                    ct_birth_date,
                                    ct_sex,
                                    ct_address,
                                    ct_cin,
                                    ct_is_alive,
                                    ct_phone_number,
                                    ct_email
                                )
                                value.append(ct_qr_code)
                                cols = cols + ", qr_code"
                                placeholder = placeholder + ", ?"

                        elif table_name == "vehicle":
                            v_plate_number = line.get("plate_number")
                            v_citizen_id = line.get("citizen_id")
                            v_vehicle_type = line.get("vehicle_type", "unknown")
                            v_brand_name = line.get("brand", "unknown")
                            v_model = line.get("model", "unknown")
                            v_color = line.get("color", "unknown")

                            for column in ("vehicle_type", "brand", "model", "color"):
                                if column in line and line[column] is None:
                                    value[list(line.keys()).index(column)] = "unknown"

                            if v_brand_name is None:
                                v_brand_name = "unknown"
                            if v_model is None:
                                v_model = "unknown"
                            if v_color is None:
                                v_color = "unknown"

                            c.execute(
                                'SELECT 1 FROM vehicle WHERE plate_number = ?',
                                (v_plate_number,)
                            )
                            if c.fetchone() is not None:
                                q = 4
                                print('the plate number used')

                            while q == 0:
                                v_serial_number = serial_generator.v_serial_number(
                                    v_brand_name,
                                    v_model,
                                    v_color
                                )
                                c.execute(
                                    f"SELECT 1 FROM {table_name} WHERE serial_number = ?",
                                    (v_serial_number,)
                                )
                                if c.fetchone() is None:
                                    value.append(v_serial_number)
                                    cols = cols + ", serial_number"
                                    placeholder = placeholder + ", ?"
                                    break

                        elif table_name == "camera":
                            c_model_name = line.get("model_name")
                            c_location_name = line.get("location_name")
                            c_latitude = float(line.get("latitude"))
                            c_longitude = float(line.get("longitude"))
                            c_operation_status = str(line.get("operational_status", "active")).strip().lower()
                            c_stream_url = line.get("stream_url")

                            if "operational_status" in line:
                                value[list(line.keys()).index("operational_status")] = c_operation_status

                            valid_statuses = (
                                "active",
                                "inactive",
                                "maintenance",
                                "offline",
                                "retired"
                            )
                            if c_operation_status not in valid_statuses:
                                raise ValueError("Invalid camera operational status.")

                            c.execute(
                                'SELECT 1 FROM camera WHERE latitude = ? AND longitude = ?',
                                (c_latitude, c_longitude)
                            )
                            if c.fetchone() is not None:
                                q = 2

                            if q == 0:
                                c.execute(
                                    'SELECT 1 FROM camera WHERE stream_url = ?',
                                    (c_stream_url,)
                                )
                                if c.fetchone() is not None:
                                    q = 3

                            if q == 0:
                                while True:
                                    c_serial_number = serial_generator.c_serial_number(
                                        c_model_name,
                                        c_latitude,
                                        c_longitude
                                    )
                                    c.execute(
                                        f"SELECT 1 FROM {table_name} WHERE serial_number = ?",
                                        (c_serial_number,)
                                    )
                                    if c.fetchone() is None:
                                        value.append(c_serial_number)
                                        cols = cols + ", serial_number"
                                        placeholder = placeholder + ", ?"
                                        break

                        if q == 1:
                            print("Please enter a file like in the template.")
                            continue
                        elif q == 2:
                            print("The longitude and latitude camera must be unique.")
                            continue
                        elif q == 3:
                            print("The stream url\'s camera must be unique.")
                            continue
                        elif q == 4:
                            continue

                        value = tuple(value)
                        c.execute(
                            f"INSERT INTO {table_name} ({cols}) VALUES ({placeholder})",
                            value
                        )
                        conn.commit()
                        fu_nbr = fu_nbr + 1
                        print(f"Inserted the {table_name} number {fu_nbr}/{tfu_mbr})")

                    except (sqlite3.Error, ValueError, TypeError) as error:
                        conn.rollback()
                        print(error)
                        continue

            break

        except FileNotFoundError:
            print("The file path does not exist.")
        except ValueError:
            print("Please enter a valid input.")
        except Exception as e:
            print(e)


# MAIN INSERTION MENU
def insert_data_DBC(c, conn):

    print(
        "--- Starting data insertion ---\n"
    )

    while True:

        try:
            inserting_type = int(input(
                "Supported insertion types:\n"
                "1. Single record.\n"
                "2. Multiple records.\n"
                "3. File.\n"
                "0. Exit.\n"
                "Choose insertion type: "
            ))

            if inserting_type == 0:
                print("Exiting insertion menu.")
                break

            elif inserting_type == 1:

                while True:

                    record_type = select_record_type()

                    if record_type is None:
                        break

                    insert_single_record(
                        c,
                        conn,
                        record_type
                    )

            elif inserting_type == 2:

                while True:

                    record_type = select_record_type()

                    if record_type is None:
                        break
                    else:
                        insert_multiple_records(
                            c,
                            conn,
                            record_type
                        )

            elif inserting_type == 3:

                while True:

                    record_type = select_record_type()

                    if record_type is None:
                        break
                    else:
                        insert_file(c,conn,record_type)
            else:
                print("Invalid insertion type.")

        except ValueError:
            print("Please enter a valid number.")


# DISCONNECT DATABASE
def disconnect(conn):
    if conn is not None:
        conn.close()
        print("Database connection closed.")
