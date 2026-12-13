from unittest.mock import Mock
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
import pytest, json

from app.models import User, Bookmark, Tag

from app.repository import get_bookmarks_for_current_user, add_bookmark, toggle_read_bookmark, \
    add_tag, delete_bookmark


@pytest.fixture(scope='module')
def db_session():
    engine = create_engine('sqlite:///:memory:')
    import app.models
    app.models.db.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()

    yield session
    engine.dispose()


@pytest.fixture(scope='module')
def seed_data(db_session):
    with open('tests/data.json') as f:
        data = json.load(f)
    user = User(username=data['username'], email=data['email'], password=data['password'])
    db_session.add(user)
    for bookmark_data in data['bookmarks']:
        bookmark = Bookmark(
            url=bookmark_data['url'],
            title=bookmark_data['title'],
            description=bookmark_data['description'],
            read=bookmark_data['read'],
            user=user
        )
        db_session.add(bookmark)
        for tag_name in bookmark_data['tags']:
            tag = db_session.scalar(select(Tag).filter_by(name=tag_name))
            if not tag:
                tag = Tag(name=tag_name)
                db_session.add(tag)
            bookmark.tags.append(tag)
    db_session.commit()
    return user


def test_current_user_bookmarks(mocker):
    mocker.patch(
        'app.repository.current_user',
        new=Mock(bookmarks=[1, 2, 3])
    )

    assert get_bookmarks_for_current_user() == [1, 2, 3]


def test_add_bookmark(db_session, seed_data, mocker):
    user = db_session.get(User, 1)
    mocker.patch(
        'app.repository.current_user',
        new=user
    )
    mocker.patch('app.repository.db.session', new=db_session)
    bookmark = add_bookmark('https://example.com', 'Example', ['tag1', 'tag2'])
    assert bookmark.url == 'https://example.com'
    assert bookmark.title == 'Example'
    assert bookmark.user_id == 1
    assert bookmark in seed_data.bookmarks


@pytest.mark.parametrize("bookmark_id, expected_result", [
    (1, False),
    (2, True),
    (3, False)
])
def test_toggle_read_bookmark_success(db_session, seed_data, mocker, bookmark_id, expected_result):
    mocker.patch(
        'app.repository.db.session',
        new=db_session
    )
    assert toggle_read_bookmark(bookmark_id) == True
    bookmark = db_session.get(Bookmark, bookmark_id)
    assert bookmark.read == expected_result


def test_toggle_read_bookmark_fail(db_session, seed_data, mocker):
    mocker.patch(
        'app.repository.db.session',
        new=db_session
    )
    assert toggle_read_bookmark(999) == False


@pytest.mark.parametrize("tag_id, expected", [
    (1, True),
    (2, True),
    (999, False),
])
def test_get_tag_by_id_success(db_session, seed_data, mocker, tag_id, expected):
    mocker.patch(
        'app.repository.db.session',
        new=db_session
    )
    tag = db_session.get(Tag, tag_id)
    assert isinstance(tag, Tag) == expected


def test_add_tag(db_session, seed_data, mocker):
    mock_db_session = mocker.patch('app.repository.db.session', new=db_session)
    bookmark = db_session.get(Bookmark, 1)
    tag_name = 'new_tag'
    add_tag(tag_name, bookmark)

    assert any(tag.name == tag_name for tag in bookmark.tags)

def test_delete_bookmark_success(db_session, seed_data, mocker):
    mocker.patch(
        'app.repository.db.session',
        new=db_session
    )
    bookmark_id = 1
    bookmark = db_session.get(Bookmark, bookmark_id)
    assert bookmark is not None

    result = delete_bookmark(bookmark_id)
    assert result is True

    deleted_bookmark = db_session.get(Bookmark, bookmark_id)
    assert deleted_bookmark is None

def test_delete_bookmark_fail(db_session, seed_data, mocker):
    mocker.patch(
        'app.repository.db.session',
        new=db_session
    )
    bookmark_id = 999
    result = delete_bookmark(bookmark_id)
    assert result is False