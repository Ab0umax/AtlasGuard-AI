import secrets
import string

def access_code(): 
    access_code = ""
    x = 2
    z = 3
    y1 = 3
    y2 = 4
    a = 0
    while a < 12:
        nchar =secrets.randbelow(4)
        if nchar == 0:
            if x > 0:
                char = ("/","?",">","<","[","]")
                access_code = access_code + str(secrets.choice(char))
                x = x - 1
        elif nchar == 1:
            if z > 0:
                access_code = access_code + str(secrets.randbelow(10))
                z = z - 1
        elif nchar == 2:
            if y1 > 0:
                access_code = access_code + str(secrets.choice(string.ascii_uppercase))
                y1 = y1 - 1
        elif nchar == 2:
            if y2 > 0:
                access_code = access_code + str(secrets.choice(string.ascii_lowercase))
                y2 = y2 - 1
        a = a + 1
    print(f"The access code is:{access_code}")
    return access_code

access_code()

