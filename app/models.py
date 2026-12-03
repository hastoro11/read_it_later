from sqlalchemy.orm import Mapped, mapped_column

from app.extensions import db

class Bookmark(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    url: Mapped[str] = mapped_column()