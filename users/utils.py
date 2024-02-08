def validate_username(username):
    # Use a regular expression to check if the username contains only letters (uppercase/lowercase) and numbers
    import re
    regex = re.compile('^[a-zA-Z0-9]+$')
    return bool(regex.match(username))
