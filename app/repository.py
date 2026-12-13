from sqlalchemy import select, func
from flask_login import current_user
from app import models

from app.extensions import db


def get_bookmarks_for_current_user():
    return current_user.bookmarks


def toggle_read_bookmark(bookmark_id):
    bookmark = db.session.get(models.Bookmark, bookmark_id)
    if bookmark:
        bookmark.read = not bookmark.read
        db.session.commit()
        return True

    return False

def get_tag_by_id(tag_id):
    return db.session.get(models.Tag, tag_id)

def add_tag(tag_name, bookmark):
    tag = db.session.scalar(select(models.Tag).filter_by(name=tag_name))
    if not tag:
        tag = models.Tag(name=tag_name)
        # db.session.add(tag)
    bookmark.tags.append(tag)
    db.session.commit()

def add_bookmark(url, title, tag_names):
    bookmark = models.Bookmark(url=url, title=title, user_id=current_user.id, description='')
    current_user.bookmarks.append(bookmark)
    for tag_name in tag_names:
        add_tag(tag_name, bookmark)
    db.session.commit()

    return bookmark

def delete_bookmark(bookmark_id):
    bookmark = db.session.get(models.Bookmark, bookmark_id)
    if bookmark:
        db.session.delete(bookmark)
        db.session.commit()
        return True
    return False

def get_bookmark_by_id(bookmark_id):
    return db.session.get(models.Bookmark, bookmark_id)

def get_user_by_username_or_email(username, email):
    return db.session.scalar(
        select(models.User).where((models.User.username == username) | (models.User.email == email))
    )