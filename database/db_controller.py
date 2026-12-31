import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import connect_db as db ,update, delete,search,backup as bk
from insert import insert_user,insert_camera,insert_citizen,insert_vehicle,insert_single_record,insert_multiple_records,insert_json_file

c,conn = db.connect()

def DBC_main_page(c,conn):
    print("====Welcom In Database Controler Main Page====")
    while True:
        try:
            page=int(input("Choise a page\n"
                            "1. Tables schema.\n"
                            "2. Data Editing page.\n"
                            "3. get a buckup."
                            "0. exit.\n"
                            "Choice: "))
            if page == 0:
                break
            elif page == 1:
                print("Uncompleted")
            elif page ==2:
                DBC_E(c, conn)
            elif page == 3:
                bk.m_back_up()
        except ValueError:
            print("Please enter a valid number.")
        except Exception as e:
            print(e)

def DBC_E(c,conn):
    print("--- Starting data ---")
    while True:
        try:
            page=int(input("What do you want to do?\n"
                                "1. search.\n" \
                                "2. insert.\n" \
                                "3. delete'\n" \
                                "4. update\n" \
                                "5. search\n" \
                                "0. exit.\n"
                                "Choice: "))
            if page == 0:
                break
            elif page == 1:
                print("Uncompleted")
            elif page ==2:
                DBC_insert_data(c, conn)
            elif page ==3:
                delete.delete_row(c,conn)
            elif page == 4 :
                update.update_record(c,conn)
            elif page == 5:
                search.search(c,conn)
        except ValueError:
            print("Please enter a valid number.")
        except Exception as e:
            print(e)

def DBC_insert_data(c, conn):
    print(
        "--- Starting data insertion ---\n"
    )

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
                    insert_single_record(c,conn,record_type,RECORD_TYPES)

            elif inserting_type == 2:
                while True:
                    record_type = select_record_type()
                    if record_type is None:
                        break
                    else:
                        insert_multiple_records(c,conn,record_type,RECORD_TYPES)

            elif inserting_type == 3:
                while True:
                    record_type = select_record_type()
                    if record_type is None:
                        break
                    else:
                        insert_json_file(c,conn,record_type,RECORD_TYPES)
            else:
                print("Invalid insertion type.")

        except ValueError:
            print("Please enter a valid number.")

DBC_main_page(c,conn)
db.disconnect(conn)