import re
def is_valid_password(password: str) -> bool:
    """Checks whether password has at least one special character,one digit,one upper case,one lower case and has at least 8 characters"""
    pattern = r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%?&])[A-Za-z\d@$!%?&]{8,}$"

    return bool(re.fullmatch(pattern, password))
    

