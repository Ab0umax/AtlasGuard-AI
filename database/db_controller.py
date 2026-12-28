import sqlite3
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import connect_db
import init_db
import frontend.pages.log_in as log_in

(c,conn) = connect_db.connect_db()
user_id = log_in.user()

init_db.insert_data_DBC(c,conn)
connect_db.disconnect(conn)