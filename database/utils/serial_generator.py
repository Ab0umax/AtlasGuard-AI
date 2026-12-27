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
    x=0
    for _ in str(c_latitude):
        x=x+1
    for _ in str(c_longitude):
        x=x+1
    code10 = "".join(str(secrets.randbelow(10)) for _ in range(10-x))
    c_serial_number = f"{c_model_name[:2].upper()}{c_latitude}:{c_longitude}{code10}"
    print(f"Serial Number: {c_serial_number}")
    return c_serial_number

def v_serial_number(v_brand_name,v_model,v_color):
    code9 = "".join(str(secrets.randbelow(10)) for _ in range(11))
    v_serial_number = f"{v_brand_name[:2].upper()}-{v_brand_name[:2].upper()}-{v_color[:3].upper()}{code9}"
    print(f"Serial Number: {v_serial_number}")
    return v_serial_number