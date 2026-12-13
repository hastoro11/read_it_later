import pytest
from app import create_app
from app.settings import DevConfig


@pytest.fixture
def app(mocker):
    mocker.patch(
        'app.settings.DevConfig.SQLALCHEMY_DATABASE_URI',
        new='sqlite:///:memory:'
    )

    app = create_app()

    yield app


@pytest.fixture
def client(app):
    return app.test_client()


def test_register_route_get(client):
    response = client.get('/auth/register')
    assert response.status_code == 200
    assert b'Register' in response.data


def test_register_route_post_valid(client, mocker, monkeypatch):
    mock_validators = mocker.patch('app.routes.auth.validators')
    mock_validators.username_validator.return_value = None
    mock_validators.email_validator.return_value = None
    mock_validators.password_validator.return_value = None
    mock_validators.password2_validator.return_value = None
    mocker_db_session = mocker.patch('app.routes.auth.db.session')
    mocker_db_session.add.return_value = None
    mocker_db_session.commit.return_value = None
    response = client.post('/auth/register', data={
        'username': 'testuser',
        'email': 'valid@example.com',
        'password': 'password123',
        'confirm_password': 'password123'
    })
    assert response.status_code == 200


def test_register_route_post_invalid(client, mocker):
    mocker.patch('app.routes.auth.validators.username_validator', side_effect=ValueError("Invalid username"))
    response = client.post('/auth/register', data={
        'username': 'invalid_user',
        'email': 'invalid_email',
        'password': 'short',
        'confirm_password': 'mismatch'
    })
    assert response.status_code == 500
    # assert b'Invalid username' in response.data


def test_login_route_get(client):
    response = client.get('/auth/login')
    assert response.status_code == 200
    assert b'Login' in response.data

def test_login_route_post_invalid(client, mocker):
    mocker.patch(
        'app.routes.auth.db.session.scalar',
        return_value=None
    )
    response = client.post('/auth/login', data={
        'identifier': 'invalid_user',
        'password': 'wrong_password'
    })
    assert response.status_code == 200
    assert b'Invalid username/email or password' in response.data

def test_login_route_post_valid(client, mocker):
    # Mock the user and password check
    mocker.patch(
        'app.routes.auth.db.session.scalar',
        return_value=mocker.Mock(password='correct_password', username='valid_user',)
    )
    mocker.patch(
        'app.routes.auth.check_password_hash',
        return_value=True
    )
    mocker.patch(
        'app.routes.auth.login_user',
        return_value=True
    )
    response = client.post('/auth/login', data={
        'identifier': 'valid_user',
        'password': 'correct_password'
    })
    assert response.status_code == 302  # Redirect to index
    assert response.headers['Location'] == '/'  # Redirect to index

def test_logout_route(client):
    response = client.get('/auth/logout')
    # print(response.headers)
    assert response.status_code == 302  # Redirect to index
    assert response.headers['Location'] == '/'  # Redirect to index

