def validate_login_input(email, password):
    # both must be in text
    if not isinstance(email, str) or not isinstance(password, str):
        return "email and password must be text"

    # neither email and password can be empty
    if email == "" or password == "":
        return "email and password are required"

    # email can be at most 254 characters
    if len(email) > 254:
        return "email is too long"

    # email must look like an email with one @, something before it and no spaces
    if email.count("@") != 1 or email.startswith("@") or " " in email:
        return "email is not valid"

    # only Cardiff Met student emails are allowed
    if not email.lower().endswith("@outlook.cardiffmet.ac.uk"):
        return "Please use your Cardiff Met email"

    # password must be 8 to 128 characters
    if len(password) < 8:
        return "password must be at least 8 characters"
    if len(password) > 128:
        return "password must be 128 characters or fewer"

    # everything is fine, so there is no error message
    return None