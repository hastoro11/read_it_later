from flask import Flask

from app.settings import DevConfig
from app.routes import main, auth

def create_app():
    app = Flask(__name__, template_folder='templates')
    app.config.from_object(DevConfig)

    app.register_blueprint(main.main, url_prefix='/')
    app.register_blueprint(auth.auth, url_prefix='/auth')
    return app