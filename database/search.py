def search(c,conn):
    print("--- search page ---")
    table_name = str(input("Enter the table* name:\n\t"))
    colunm = str(input("Enter the colunm* name:\nNote:for all colunm put \'*\'\n"\
                   "Note u can put multiple colunm.e.g: colunm1,colun2\n\t"))
    resulta = {table_name:[]}
    limit = str(input("Enter a limit:\nNote:u can take it empty.\nNot: u can use OFFSET\n\t")).strip()
    if limit:
        limit= f"LIMIT {limit}"
    where_co =str(input("Enter a where condition:\nNote:u can take it empty.\nNote:u can use LIKE.\n\t")).strip()
    if where_co:
        where_co= f"WHERE {where_co}"
        while True :
            if str(input("Do you wan to add other co?(y/n)")).upper() == "Y":
                    where_co = where_co + str(input("Chose an opperiture system.\n(AND/OR...)")).upper() + input("Enter the condation:\n(E.g. user_cin = \'KA852\')\n\t")
            else:
                break
    order = input("Enter why of the order:\nNote:u can take it empty.\n\t")
    if order:
        order= f"ORDER BY {order}"
        while True :
            if str(input("Do you wan to add other co?(y/n)")).upper() == "Y":
                    order = order + str(input("Chose an opperiture system.\n(AND/OR...)")).upper() + input("Enter the condation:\n(E.g. user_cin = \'KA852\')\n\t")
            else:
                break
    c.execute(f"PRAGMA table_info('{table_name}')")
    table_info = c.fetchall()
    title = []
    dict_title = {}
    i = 0
    for or_table_info in table_info:
        dict_title[or_table_info[1]] = 0
        i = i +1
        title.append(or_table_info[1])
    c.execute(f"""
    SELECT {colunm} FROM {table_name} {where_co} {order} {limit} 
""")
    rows =c.fetchall()
    for row in rows:
        i = 0 
        for x in row:
            dict_title[title[i]]=x
            i = i+1
    resulta[table_name].append(dict(dict_title))
    print (resulta)
    conn.commit()