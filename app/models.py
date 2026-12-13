from datetime import datetime, UTC

from sqlalchemy.orm import Mapped, mapped_column, relationship
from flask_login import UserMixin
from werkzeug.security import generate_password_hash

from app.extensions import db

class User(db.Model, UserMixin):
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(unique=True, nullable=False)
    email: Mapped[str] = mapped_column(unique=True, nullable=False)
    _password: Mapped[str] = mapped_column(nullable=False)

    bookmarks: Mapped[list["Bookmark"]] = relationship(back_populates='user')

    @property
    def password(self):
        return self._password

    @password.setter
    def password(self, value):
        self._password = generate_password_hash(value)

        def __repr__(self) -> str:
            return f"<User(id={self.id}, username={self.username}, email={self.email}, bookmarks={self.bookmarks})>"

class Bookmark(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    url: Mapped[str] = mapped_column()
    title: Mapped[str] = mapped_column()
    description: Mapped[str] = mapped_column()
    user_id: Mapped[int] = mapped_column(db.ForeignKey('user.id', name='fk_bookmark_user_id'), nullable=False)
    read: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(default=lambda : datetime.now(UTC))

    user: Mapped[User] = relationship(back_populates='bookmarks')
    tags: Mapped[list["Tag"]] = relationship(
        "Tag",
        secondary="bookmark_tag",
        back_populates="bookmarks"
    )

class Tag(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=True, nullable=False)

    bookmarks: Mapped[list["Bookmark"]] = relationship(
        "Bookmark",
        secondary="bookmark_tag",
        back_populates="tags"
    )

class BookmarkTag(db.Model):
    __tablename__ = "bookmark_tag"
    bookmark_id: Mapped[int] = mapped_column(db.ForeignKey('bookmark.id'), primary_key=True)
    tag_id: Mapped[int] = mapped_column(db.ForeignKey('tag.id'), primary_key=True)