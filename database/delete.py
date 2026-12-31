import backup as bk
def delete_row(c,conn):
    print('--- Starting data deleting ---')
    while True: 
        try:
            table_name = input("which table you want to delete from?\n"
                               "0.Back\n\t")
            
            if table_name == 0 or table_name =="0":
                break
            where_con = input("Enter the condation:" \
                                "\nE.g. user_cin = 'KA852,\n\t")
            while True :
                if str(input("Do you wan to add other condition?(y/n)")).upper().split() == "Y":
                    where_con = where_con + str(input("Chose an opperiture system.\n(AND/OR...)")).upper().split() + input("Enter the condation:" \
                                "\n(E.g. user_cin = \'KA852\')\n\t")
                else:
                    break
            c.execute(f'SELECT * FROM {table_name} WHERE {where_con}')
            
            print(c.fetchall())
            configrition = input("Do you want to stop the action?\n(0.for stop/ any key for complet)")
            if configrition == 0:
                continue
            bk.m_back_up()
            c.execute(f'DELETE FROM {table_name} WHERE {where_con}')          
            conn.commit
        except Exception as e:
            print(e)
