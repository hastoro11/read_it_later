from flask import Flask, render_template
from dotenv import load_dotenv

from app.settings import DevConfig
from app.routes import main, auth
from app.extensions import db, login_manager, migrate
from app import models
from app.manage import register_commands

load_dotenv()

def create_app():
    app = Flask(__name__, template_folder='templates', static_folder='static')
    app.config.from_object(DevConfig)


    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    login_manager.login_view = 'auth.login'

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(models.User, int(user_id))

    register_commands(app)
    error_handling(app)

    app.register_blueprint(main.main, url_prefix='/')
    app.register_blueprint(auth.auth, url_prefix='/auth')

    return app

def error_handling(app):
    @app.errorhandler(403)
    def forbidden(error):
        return render_template('403.html'), 403

    @app.errorhandler(404)
    def page_not_found(error):
        return render_template('404.html'), 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        return render_template('405.html'), 405

    @app.errorhandler(500)
    def internal_server_error(error):
        return render_template('500.html'), 500