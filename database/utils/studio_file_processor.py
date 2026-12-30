import json
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def is_path_exist(record_name):
    file_path = input(f"Enter the file path for {record_name}:  \n\t").strip()
    if not file_path:
        print("Please enter a valid file path.")
        exicting = False
    else:
        exicting = True
    return file_path, exicting

def templite_chick(file_path,table_name,c):
    access_columns = {
                        "vehicle": (
                            ("serial_number","vehicle_id"),
                            ("plate_number","citizen_id","vehicle_type","brand"
                             ,"model","color","manufacture_year","ownership_start_date"
                             ,"ownership_end_date","decommission_date")
                        ),
                        "citizen": (
                            ("citizen_id","serial_number", "qr_code"),
                            ("cin","first_name","last_name","birth_date",
                             "sex","address","is_alive","administration_status"
                             ,"phone_number","email","photo_url")
                        ),
                        "users": (
                            ("user_id","serial_number", "qr_code","access_code"),
                            ("CIN","access_id","role_id","first_name","last_name"
                             ,"sex","email","phone_number","birth_date"
                             ,"photo_url","assigned_at","role_assigned_at")
                        ),
                        "camera": (
                            ("camera_id","serial_number", "qr_code"),
                            ("latitude", "longitude","stream_url","model_name",
                             "location_name","operational_status")
                        )
                    }
    not_allowed_columns, required = access_columns[table_name]
    with open(file_path, "r", encoding="utf-8") as file:
        ufile = json.load(file)
    if not isinstance(ufile, list):
        print("Please enter a file like in the template.")
        result = False
    result = True
    c.execute(f"PRAGMA table_info({table_name})")
    table_info = c.fetchall()
    table_columns = {row[1] for row in table_info}
    for line in ufile:
        q = 0
        if not isinstance(line, dict):
            print("Please enter a file like in the template.")
            result = False
        elif any(col not in line for col in required):
            print(f"Missing required column(s): {required}")
            result = False
        elif any(key in not_allowed_columns for key in line):
            print("Unsupported column found.")
            result = False
        elif any(key not in table_columns for key in line):
            print("Unsupported column found.")
            result = False
    return ufile, result , line , q 
