import init_db
import log_in

(c,conn) = init_db.connect_db()
user_id = log_in.user()

init_db.insert_data_DBC(c,conn)
init_db.disconnect(conn)