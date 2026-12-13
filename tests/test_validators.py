from sys import path

import app.validators as validators
import pytest

@pytest.mark.parametrize(
    "username",
    [
        '', '1', 'w'*21, '--.'
    ]
)
def test_username_validator_fail(username):
    with pytest.raises(ValueError):
        validators.username_validator(username)

def test_username_validator_success():
    # Valid username
    assert validators.username_validator("valid_username") is None


def test_email_validator_success():
    # Valid email
    assert validators.email_validator('mail@mail.com') is None

@pytest.mark.parametrize(
    'inv_email',
    [
        '',
        'mail@mail',
        'mail.mail',
        '@mail.com',
        None
    ]
)
def test_email_validator_fail(mocker, inv_email):
    with pytest.raises(ValueError):
        assert validators.email_validator(pytest.param('inv_email'))

@pytest.mark.parametrize(
    'inv_pw',
    ['', '12345','12'*12, 'őő%']
)
def test_password_validator_fail(inv_pw):
    with pytest.raises(ValueError):
        validators.password_validator(inv_pw)

def test_password_validator_success():
    # Valid password
    assert validators.password_validator('valid_password') is None

def test_password2_validator_success():
    # Matching passwords
    assert validators.password2_validator('password', 'password') is None


def test_password2_validator_fail():
    # Non-matching passwords
    with pytest.raises(ValueError, match='Passwords do not match'):
        validators.password2_validator('password1', 'password2')


def test_url_validator_success():
    # Valid URL
    assert validators.url_validator('https://www.example.com') is None

@pytest.mark.parametrize(
    'inv_url',
    [
        'invalid-url',
        'www.example.com',
        'http:/example.com'
    ]
)
def test_url_validator_fail(inv_url):
    # Invalid URL
    with pytest.raises(ValueError):
        validators.url_validator(inv_url)