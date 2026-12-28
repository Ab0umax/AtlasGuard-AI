import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import connect_db as db
import init_db
import auth.log_in as log_in

c,conn = db.connect_db()
user_id = log_in.user()

init_db.insert_data_DBC(c,conn)
db.disconnect(conn)