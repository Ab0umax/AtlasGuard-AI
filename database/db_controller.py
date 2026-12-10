import init_db , log_in

db = init_db
db.connect_db()
(c,conn) = db.connect_db()
user_id = log_in.user()

db.insert_data(c,conn,user_id)
db.disconnect(conn)