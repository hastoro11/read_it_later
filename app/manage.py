import click
from flask import Flask
from flask.cli import AppGroup
import json
from datetime import datetime


def register_commands(app: Flask):
    cli = AppGroup('init', help='Commands for initializing the database and seeding data.')

    @click.command('drop-db')
    def drop_db():
        """Drop the database tables."""
        from app.extensions import db
        db.drop_all()
        click.echo("Database tables dropped.")

    @click.command('create-db')
    def create_db():
        """Create the database tables."""
        from app.extensions import db
        db.create_all()
        click.echo("Database tables created.")

    @click.command('seed-data')
    def seed_data():
        """Seed the database with initial data."""
        from app.extensions import db
        from app.models import User, Bookmark, Tag
        # db.drop_all()
        # db.create_all()

        with open('test_data.json') as f:
            data = json.load(f)
        for user in data['users']:
            new_user = User(username=user['username'], email=user['email'])
            new_user.password = user['password']
            db.session.add(new_user)
            for bookmark in user['bookmarks']:
                new_bookmark = Bookmark(
                    url=bookmark['url'],
                    title=bookmark['title'],
                    user=new_user,
                    read=bookmark['read'],
                    description=bookmark['description'],
                    created_at=datetime.fromisoformat(bookmark['created_at']),
                )
                db.session.add(new_bookmark)
                for tag_name in bookmark['tags']:
                    tag = db.session.scalar(db.select(Tag).filter_by(name=tag_name))
                    if not tag:
                        tag = Tag(name=tag_name)
                        db.session.add(tag)
                    new_bookmark.tags.append(tag)

        db.session.commit()

    cli.add_command(drop_db)
    cli.add_command(create_db)
    cli.add_command(seed_data)

    app.cli.add_command(cli)
