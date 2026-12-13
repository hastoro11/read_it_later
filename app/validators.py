import validators

def username_validator(username):
    allowed_chars = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_'
    for ch in username:
        if ch not in allowed_chars:
            raise ValueError("Username contains invalid characters, only letters, numbers, and _ are allowed")
    if not username:
        raise ValueError("Username cannot be empty")
    if len(username) < 3:
        raise ValueError("Username must be at least 3 characters long")
    if len(username) > 20:
        raise ValueError("Username cannot be longer than 20 characters")


def email_validator(email):
    if not email:
        raise ValueError("Email cannot be empty")
    if not validators.email(email):
        raise ValueError("Email must be a valid email address")


def password_validator(password):
    allowed_chars = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.-_?: @!#$%*'
    for char in password:
        if char not in allowed_chars:
            raise ValueError("Password contains invalid characters, only letters, numbers, "
                             "and .-_?:@!#$%* are allowed")
    if not password:
        raise ValueError("Password cannot be empty")
    if len(password) < 6:
        raise ValueError("Password must be at least 6 characters long")
    if len(password) > 20:
        raise ValueError("Password cannot be longer than 20 characters")

def password2_validator(password, confirm_password):
    if password != confirm_password:
        raise ValueError("Passwords do not match")

def url_validator(url):
    if not validators.url(url):
        raise ValueError("URL must be a valid URL")