import secrets

def u_serial_number(u_access_name,u_access_id):
    x =0
    for _ in str(u_access_id):
        x=x+1
    code11 = "".join(str(secrets.randbelow(10)) for _ in range(11-x))
    u_serial_number = f"{u_access_name[:2].upper()}{u_access_id}{code11}"
    print(f"Serial Number: {u_serial_number}")
    return u_serial_number
def c_serial_number(c_model_name,c_latitude,c_longitude):
    pass
def v_serial_number():
    pass