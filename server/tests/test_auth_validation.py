from auth_validation import validate_login_input

# a good email and password to use in the tests
good_email = "student@outlook.cardiffmet.ac.uk"
good_password = "password123"


# these should be accepted, the function gives back None when everything is fine)
def test_good_login_is_accepted():
    assert validate_login_input(good_email, good_password) is None


# these should be rejected, the function gives back an error message)
def test_empty_email_is_rejected():
    assert validate_login_input("", good_password) is not None


def test_empty_password_is_rejected():
    assert validate_login_input(good_email, "") is not None


def test_numbers_instead_of_text_are_rejected():
    assert validate_login_input(12345, good_password) is not None
    assert validate_login_input(good_email, 12345678) is not None


def test_email_without_an_at_sign_is_rejected():
    assert validate_login_input("studentoutlook.cardiffmet.ac.uk", good_password) is not None


def test_non_university_email_is_rejected():
    assert validate_login_input("student@gmail.com", good_password) is not None


def test_email_that_is_too_long_is_rejected():
    long_email = "a" * 250 + "@outlook.cardiffmet.ac.uk"
    assert validate_login_input(long_email, good_password) is not None


def test_password_that_is_too_short_is_rejected():
    assert validate_login_input(good_email, "a" * 7) is not None


def test_password_that_is_too_long_is_rejected():
    assert validate_login_input(good_email, "a" * 129) is not None


# sql injection style input
def test_sql_injection_style_email_is_rejected():
    assert validate_login_input("' OR '1'='1", good_password) is not None