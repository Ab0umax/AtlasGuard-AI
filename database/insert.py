import sqlite3
from datetime import date
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils import qr_generator as qr ,serial_generator , studio_file_processor as fchick , default_access_code as acs_code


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

    print("Creating user\'s serial number...")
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
    print("Creating user\'s Access code...")
    u_access_code = acs_code.access_code()
    print("Creating user\'s QR code...")

    u_qr_code = qr.u_qr_generator(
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
            role_assigned_at,
            access_code
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,?)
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
        u_role_assigned_at,
        u_access_code)
        )

    print("User added successfully.")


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

    administration_status = (
        "active",
        "inactive",
        "under_review",
        "flagged",
        "suspended",
        "archived"
    )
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

    ct_qr_code = qr.ct_qr_generator(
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


def insert_single_record(c, conn, record_type,RECORD_TYPES):

    record_name, insert_function , table_name = RECORD_TYPES[record_type]

    try:
        insert_function(c)
        conn.commit()

        print(f"{record_name.capitalize()} saved successfully.")

    except (sqlite3.Error, ValueError) as error:
        conn.rollback()
        print(f"Could not save record: {error}")


def insert_multiple_records(c, conn, record_type,RECORD_TYPES):

    record_name, insert_function , table_name = RECORD_TYPES[record_type]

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


def insert_json_file(c,conn, record_type,RECORD_TYPES):
    record_name, _ , table_name= RECORD_TYPES[record_type]
    while True:
        try:
            file_path, exicting = fchick.is_path_exist(record_name)
            if exicting == False:
                continue
            else:
                ufile,result , line , q = fchick.templite_chick(file_path,table_name,c)
                if not result:
                    continue

                tfu_mbr = len(ufile)
                fu_nbr = 0

                cols = ", ".join(line.keys())
                placeholder = ", ".join("?" for _ in line)
                value = list(line.values())
                try:
                    if table_name == "users":
                        u_role_id = line.get("role_id")
                        c.execute(f"SELECT role_name FROM access WHERE role_id = {u_role_id}")
                        u_role_name = c.fetchone()[0]
                        u_access_id = line.get("access_id")
                        c.execute(f"SELECT access_name FROM access WHERE access_id = {u_access_id}")
                        u_access_name = c.fetchone()[0]
                        print("Creating user's serial number...")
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
                        
                        print("Creating user's access code...")

                        u_access_code = acs_code.access_code()
                        value.append(u_access_code)
                        cols = cols + ", access_code"
                        placeholder = placeholder + ", ?"

                        print("Creating user's QR code...")
                        u_first_name = line.get("first_name")
                        u_last_name = line.get("last_name")
                        u_sex = str(line.get("sex")).strip().upper()
                        u_cin = line.get("CIN")
                        u_email = line.get("email")
                        u_phone_number = line.get("phone_number")
                        u_birth_date = line.get("birth_date")
                        u_photo_url = line.get("photo_url")
                        u_assigned_at = line.get("assigned_at")
                        u_role_assigned_at = line.get("role_assigned_at")
                        u_qr_code = qr.u_qr_generator(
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
                        ct_first_name = line.get("first_name")
                        ct_last_name = line.get("last_name")
                        ct_birth_date = line.get("birth_date")
                        ct_sex = str(line.get("sex")).strip().upper()
                        ct_address = line.get("address")
                        ct_cin = line.get("cin")
                        ct_is_alive = str(line.get("is_alive")).strip().upper()
                        ct_phone_number = line.get("phone_number")
                        ct_email = line.get("email")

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
                            ct_qr_code = qr.ct_qr_generator(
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
                        c_operation_status = str(line.get("operational_status")).strip().lower()
                        c_stream_url = line.get("stream_url")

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