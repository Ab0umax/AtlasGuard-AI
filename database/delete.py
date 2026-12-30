import sqlite3

def delete_row(c,conn):
    while True: 
        try:
            print('--- Starting data deleting ---')
            table_name = input("which table you want to delete from?\n"
                               "0.Back\n\t")
            
            if table_name == 0 or table_name =="0":
                break

            row_id = str(input("Enter the ROWID:(Tap \"a\" for the advance opchine)\n\t")).lower().split()
            if row_id == "a":
                where_con = input("Enter the condation:" \
                                "\nE.g. user_cin = 'KA852' AND user_phonr_number = '0656230214'")
                c.execute(f'SELECT * FROM {table_name} WHERE {where_con}')
                print(c.fetchall())
                configrition = input("Do you want to stop the action?\n(0.for stop/ any key for complet)")
                if configrition == 0:
                    continue
                c.execute(f'DELETE FROM {table_name} WHERE {where_con}')
                continue
            row_id = int(row_id)
            c.execute(f'SELECT * FROM {table_name} WHERE ROWID = ?',(row_id,))
            print(c.fetchall())
            configrition = input("Do you want to stop the action?\n(0.for stop/ any key for complet)")
            if configrition == 0:
                continue
            c.execute(f'DELETE FROM {table_name} WHERE ROWID = ?',(row_id,))                
        except Exception as e:
            print(e)
        finally:
            conn.commit
