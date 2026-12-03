from flask import Blueprint, render_template

main = Blueprint('main', __name__)

@main.route('/')
def index():
    return render_template('landing.html')

@main.route('/bookmarks')
def bookmarks():
    return render_template('bookmarks.html')