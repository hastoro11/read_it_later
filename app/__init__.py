from flask import Flask
from flask_migrate import Migrate

from app.settings import DevConfig
from app.routes import main, auth
from app.extensions import db
from app import models

def create_app():
    app = Flask(__name__, template_folder='templates')
    app.config.from_object(DevConfig)

    db.init_app(app)
    migrate = Migrate(app, db)

    app.register_blueprint(main.main, url_prefix='/')
    app.register_blueprint(auth.auth, url_prefix='/auth')
    return app