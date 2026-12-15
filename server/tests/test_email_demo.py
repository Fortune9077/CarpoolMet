# Constants from the original auth_validation.py
UNI_DOMAIN = "@outlook.cardiffmet.ac.uk"
MAX_EMAIL_LENGTH = 254


# NEW: Email validation function copied from the finished project
def check_email(email):
    # Gives back an error message if the email is not allowed, otherwise None
    if len(email) > MAX_EMAIL_LENGTH:
        return "email is too long"

    # REFACTORED: Check whether the email has an invalid format
    invalid_format = (
        email.count("@") != 1
        or email.startswith("@")
        or " " in email
    )

    if invalid_format:
        return "email is not valid"

    if not email.lower().endswith(UNI_DOMAIN):
        return "Please use your Cardiff Met email"

    return None


# Original test – unchanged
def test_valid_cardiff_met_email():
    assert check_email("student@outlook.cardiffmet.ac.uk") is None