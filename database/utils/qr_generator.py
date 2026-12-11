import qrcode

def u_qr_generator(u_serial_number,u_access_name,u_role_name,u_first_name,u_last_name,
                    u_sex,u_cin,u_email,u_phone_number,u_birth_date,
                   u_photo_url,u_assigned_at,u_role_assigned_at):
    pronounce = "Its"
    if u_sex == 'M':
        u_gender = 'Male'
        pronounce = 'His'
    elif u_sex == 'F':
        u_gender = 'Female'
        pronounce = 'Her'
    else:
        u_gender = 'Unknown'
    qr_code_text = ("---user information---\n"
                    f"Name:\t\t{u_first_name} {u_last_name}\n"
                    f"Photo:\t\t{u_photo_url}\n"
                    f"Gender:\t\t{u_gender}\n"
                    f"Birth date:\t{u_birth_date}\n"
                    f"Start at:\t{u_assigned_at}\n"
                    f"Serial number:\t{u_serial_number}\n"
                    f"CIN:\t\t{u_cin}\n"
                    f"{pronounce} role:\t{u_role_name}\n"
                    f"Start it at:\t{u_role_assigned_at}\n"
                    f"{pronounce} access:\t{u_access_name}\n"
                    f"E-mail address:\t{u_email}\n"
                    f"Phone number:\t{u_phone_number}\n")
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=4,
    )
    qr.add_data(qr_code_text)
    qr.make(fit=True)

    matrix = qr.get_matrix()
    bit_string = "".join("1" if cell else "0" for row in matrix for cell in row)
    padded_bits = bit_string.ljust(((len(bit_string) + 7) // 8) * 8, "0")
    u_qr_code = int(padded_bits, 2).to_bytes(len(padded_bits) // 8, byteorder="big")
    return u_qr_code.hex()

def ct_qr_generator(ct_first_name,ct_last_name,ct_birth_date,
                    ct_sex,ct_address,ct_cin,ct_is_alive,ct_phone_number,
                    ct_email):
    pronounce = "Its"
    if ct_sex == 'M':
        ct_gender = 'Male'
        pronounce = 'His'
    elif ct_sex == 'F':
        ct_gender = 'Female'
        pronounce = 'Her'
    else:
        ct_gender = 'Unknown'
    if ct_is_alive == 'y':
        is_alive = 'alive'
    elif ct_is_alive == 'n':
        is_alive = 'died'
    else:
        is_alive = 'undefined'
    qr_code_text = ("---citizen information---\n"
                    f"Name:\t\t{ct_first_name} {ct_last_name}\n"
                    f"Gender:\t\t{ct_gender}\n"
                    f"Birth date:\t{ct_birth_date}\n"
                    f"{pronounce} address:\t{ct_address}\n"
                    f"IS alive:\t{is_alive}\n"
                    f"CIN:\t\t{ct_cin}\n"
                    f"E-mail address:\t{ct_email}\n"
                    f"Phone number:\t{ct_phone_number}\n")
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=4,
    )
    qr.add_data(qr_code_text)
    qr.make(fit=True)

    matrix = qr.get_matrix()
    bit_string = "".join("1" if cell else "0" for row in matrix for cell in row)
    padded_bits = bit_string.ljust(((len(bit_string) + 7) // 8) * 8, "0")
    ct_qr_code = int(padded_bits, 2).to_bytes(len(padded_bits) // 8, byteorder="big")
    return ct_qr_code.hex()
