import pytest

from app import create_app
from app.extensions import db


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

@pytest.fixture
def logged_in_client(app, client):
    app.config['SECRET_KEY'] = 'test_secret_key'
    from app import models

    with app.app_context():
        # Create a test user
        db.create_all()
        test_user = models.User(username='testuser', email='valid@example.com', password='password123')
        models.db.session.add(test_user)
        models.db.session.commit()

    # Log in the test user
    response = client.post('/auth/login', data={
        'identifier': 'testuser',
        'password': 'password123'
    })

    assert response.status_code == 302  # Redirect to index
    yield client

    with app.app_context():
        # Clean up the test user after the test
        models.db.session.delete(test_user)
        models.db.session.commit()
        db.engine.dispose()

def test_index_route(client):
    response = client.get('/')
    assert response.status_code == 200
    # print(response.data)
    assert b'Read-It-Later Manager' in response.data

def test_bookmarks_route_logged_in(logged_in_client, mocker):
    response = logged_in_client.get('/bookmarks', query_string={'tag_id': 1})
    assert response.status_code == 200
    # print(response.data)
    assert b'Save a New Bookmark' in response.data


def test_add_bookmark_route_logged_in(logged_in_client, mocker):
    mocker.patch(
        'app.routes.main.validators.url_validator',
        return_value=None
    )
    mocker.patch(
        'app.routes.main.repo.add_bookmark',
        return_value=None
    )

    response = logged_in_client.post('/add_bookmark/', data={
        'bookmark_url': 'https://example.com',
        'custom_title': 'Example Title',
        'bookmark_tags': 'tag1, tag2'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b'Bookmark saved!' in response.data


def test_add_bookmark_route_invalid_url(logged_in_client, mocker):
    mocker.patch(
        'app.routes.main.validators.url_validator',
        side_effect=ValueError("Invalid URL")
    )

    response = logged_in_client.post('/add_bookmark/', data={
        'bookmark_url': 'invalid-url',
        'custom_title': 'Example Title',
        'bookmark_tags': 'tag1, tag2'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b'Invalid URL' in response.data

def test_add_bookmark_route_no_custom_title(logged_in_client, mocker):
    mocker.patch(
        'app.routes.main.validators.url_validator',
        return_value=None
    )
    mocker.patch(
        'app.routes.main.utils.get_custom_title',
        return_value='Generated Title'
    )
    mocker.patch(
        'app.routes.main.repo.add_bookmark',
        return_value=None
    )

    response = logged_in_client.post('/add_bookmark/', data={
        'bookmark_url': 'https://example.com',
        'custom_title': '',
        'bookmark_tags': 'tag1, tag2'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b'Bookmark saved!' in response.data

def test_add_bookmark_route_no_custom_title2(logged_in_client, mocker):
    mocker.patch(
        'app.routes.main.validators.url_validator',
        return_value=None
    )
    mocker.patch(
        'app.routes.main.utils.get_custom_title',
        return_value=None
    )
    mocker.patch(
        'app.routes.main.repo.add_bookmark',
        return_value=None
    )

    response = logged_in_client.post('/add_bookmark/', data={
        'bookmark_url': 'https://example.com',
        'custom_title': '',
        'bookmark_tags': 'tag1, tag2'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b'Bookmark saved!' in response.data

def test_toggle_read_route_success(logged_in_client, mocker):
    mocker.patch(
        'app.routes.main.repo.toggle_read_bookmark',
        return_value=True
    )

    response = logged_in_client.post('/toggle_read/1', follow_redirects=True)

    assert response.status_code == 200

def test_toggle_read_route_fail(logged_in_client, mocker):
    mocker.patch(
        'app.routes.main.repo.toggle_read_bookmark',
        return_value=False
    )

    response = logged_in_client.post('/toggle_read/1', follow_redirects=True)

    assert response.status_code == 200


def test_delete_bookmark_route_success(logged_in_client, mocker):
    mocker.patch(
        'app.routes.main.repo.delete_bookmark',
        return_value=True
    )

    response = logged_in_client.post('/delete_bookmark/1', follow_redirects=True)

    assert response.status_code == 200

def test_delete_bookmark_route_fail(logged_in_client, mocker):
    mocker.patch(
        'app.routes.main.repo.delete_bookmark',
        return_value=False
    )

    response = logged_in_client.post('/delete_bookmark/1', follow_redirects=True)

    assert response.status_code == 200
    # assert b'Bookmark not found.' in response.data