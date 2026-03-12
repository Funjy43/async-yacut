import re


def is_valid_short_id(short_id):
    pattern = r'^[A-Za-z0-9]+$'
    if re.fullmatch(pattern, short_id):
        return True
    return False
