import backup as bk
def update_record(c, conn):
    print('--- Updating data ---')
    while True:
        try:
            table_name = input("which table you want to change in from?\n"
                                "0.Back\n\t")
                        
            if table_name == 0 or table_name =="0":
                break
            where_con = input("Enter the condation:" \
                                "\nE.g. user_cin = 'KA852'\n\t")
            while True :
                if str(input("Do you wan to add other condition?(y/n)")).upper() == "Y":
                    where_con = where_con + str(input("Chose an opperiture system.\n(AND/OR...)")).upper() + input("Enter the condation:\n(E.g. user_cin = \'KA852\')\n\t")
                else:
                    break
            set_con = input("Enter the update info:\n(first_name = 'Mohamed')\n\t")
            while True :
                    if str(input("Do you wan to update more?(y/n)")).upper() == "Y":
                        set_con = set_con + "," + input("Enter the condation:\n(E.g. user_cin = \'KA852\')\n\t")
                    else:
                        break
            bk.m_back_up()
            c.execute(f'''UPDATE {table_name} SET {set_con} WHERE {where_con};''')
            conn.commit()
        except Exception as e:
            print(e)