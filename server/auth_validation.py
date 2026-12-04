# the rules for a login, written once so they are easy to change
UNI_DOMAIN = "@outlook.cardiffmet.ac.uk"
MAX_EMAIL_LENGTH = 254
MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 128


def check_email(email):
    # gives back an error message if the email is not allowed, otherwise None
    if len(email) > MAX_EMAIL_LENGTH:
        return "email is too long"
    if email.count("@") != 1 or email.startswith("@") or " " in email:
        return "email is not valid"
    if not email.lower().endswith(UNI_DOMAIN):
        return "Please use your Cardiff Met email"
    return None


def check_password(password):
    # gives back an error message if the password is not allowed, otherwise None
    if len(password) < MIN_PASSWORD_LENGTH:
        return f"password must be at least {MIN_PASSWORD_LENGTH} characters"
    if len(password) > MAX_PASSWORD_LENGTH:
        return f"password must be {MAX_PASSWORD_LENGTH} characters or fewer"
    return None


def validate_login_input(email, password):
    # both must be text
    if not isinstance(email, str) or not isinstance(password, str):
        return "email and password must be text"

    # neither can be empty
    if email == "" or password == "":
        return "email and password are required"

    email_error = check_email(email)
    if email_error:
        return email_error

    return check_password(password)