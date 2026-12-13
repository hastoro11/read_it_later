from flask import Blueprint, render_template, request, session, redirect
from flask_login import login_required, current_user


from app import validators, utils
import app.repository as repo

main = Blueprint('main', __name__)

@main.route('/')
def index():
    return render_template('landing.html')

@main.route('/bookmarks', methods=['GET'])
@login_required
def bookmarks():
    bookmarks = repo.get_bookmarks_for_current_user()
    messages = session.pop('messages', [])
    tag_id = request.args.get('tag_id', type=int)
    tag = repo.get_tag_by_id(tag_id) if tag_id else None
    if tag_id is not None:
        bookmarks = [b for b in bookmarks if any(tag.id == tag_id for tag in b.tags)]

    context = {
        'bookmarks': bookmarks,
        'unread_count': sum(1 for b in bookmarks if not b.read),
        'read_count': sum(1 for b in bookmarks if b.read),
        'tag': tag,
        'messages': messages
    }
    return render_template('bookmarks.html', **context)

@main.route('/add_bookmark/', methods=['POST'])
@login_required
def add_bookmark():
    # Implementation for adding bookmarks will go here
    bookmark_url = request.form.get('bookmark_url')
    session['messages'] = []  # Initialize messages list
    errors = False
    try:
        validators.url_validator(bookmark_url)
    except ValueError as e:
        session['messages'].append({'type': 'error', 'text': str(e)})
        errors = True

    custom_title = request.form.get('custom_title')
    if not custom_title:
        custom_title = utils.get_custom_title(bookmark_url)
        if not custom_title:
            custom_title = bookmark_url

    bookmark_tags = request.form.get('bookmark_tags')
    tags = [tag.strip() for tag in bookmark_tags.lower().split(',')]

    print(bookmark_url, custom_title, tags)
    if not errors:
        repo.add_bookmark(bookmark_url, custom_title, tags)
        session['messages'].append({'type': 'success', 'text': 'Bookmark saved!'})
    return redirect('/bookmarks')

@main.route('/toggle_read/<int:bookmark_id>', methods=['POST'])
@login_required
def toggle_read(bookmark_id):
    session['messages'] = []
    bookmark = repo.get_bookmark_by_id(bookmark_id)
    if not bookmark or bookmark.user_id != current_user.id:
        session['messages'].append({'type': 'error', 'text': 'Bookmark not found or unauthorized.'})
        return redirect('/bookmarks')
      # Initialize messages list
    success = repo.toggle_read_bookmark(bookmark_id)
    if not success:
        session['messages'].append({'type': 'error', 'text': 'Bookmark not found.'})
    return redirect('/bookmarks')


@main.route('/delete_bookmark/<int:bookmark_id>', methods=['POST'])
@login_required
def delete_bookmark(bookmark_id):
    session['messages'] = []
    bookmark = repo.get_bookmark_by_id(bookmark_id)
    if not bookmark or bookmark.user_id != current_user.id:
        session['messages'].append({'type': 'error', 'text': 'Bookmark not found or unauthorized.'})
        return redirect('/bookmarks')
     # Initialize messages list
    success = repo.delete_bookmark(bookmark_id)
    if not success:
        session['messages'].append({'type': 'error', 'text': 'Bookmark not found.'})
    else:
        session['messages'].append({'type': 'success', 'text': 'Bookmark deleted successfully.'})
    return redirect('/bookmarks')