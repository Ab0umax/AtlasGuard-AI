import os, sys, sqlite3
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import connect_db as db
from datetime import datetime as dt

def run_b_up():
    file_path = "last_date.txt"
    with open(file_path,"r") as r:
        ref_date = r.read()
    ref_date = dt.strptime(ref_date, "%Y-%m-%d").date()
    date = dt.today().date()
    while True:
        if date > ref_date:
            ref_date = date
            with open(file_path, "w") as f:
                f.write(str(ref_date))
                return True , date
        return False,date



def back_up():
    start, date_time = run_b_up()
    while start:
        os.makedirs("backups", exist_ok=True)
        backup_path = f"backups/atlasguard_{date_time}.sqlite"

        src = sqlite3.connect("atlasguard.sqlite")
        dst = sqlite3.connect(backup_path)
        with dst:
            src.backup(dst)
            dst.close()
            src.close()

        print(f"Backup completed: {backup_path}")
        break
def m_back_up():
    start, date_time = run_b_up()
    os.makedirs("backups", exist_ok=True)
    backup_path = f"backups/atlasguard_{date_time}.sqlite"

    src = sqlite3.connect("atlasguard.sqlite")
    dst = sqlite3.connect(backup_path)
    try:
        with dst:
            src.backup(dst)
    finally:
        dst.close()
        src.close()

    print(f"Backup completed: {backup_path}")