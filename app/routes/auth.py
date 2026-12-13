from flask import Blueprint, render_template, request, redirect, url_for
from sqlalchemy import select
from werkzeug.security import check_password_hash
from flask_login import login_user, logout_user

from app import validators
from app.models import User
from app.extensions import db
import app.repository as repo

auth = Blueprint('auth', __name__)


@auth.route('/login', methods=['GET', 'POST'])
def login():
    errors = []
    if request.method == 'POST':
        identifier = request.form.get('identifier')
        password = request.form.get('password')
        print(identifier, password)
        user = db.session.scalar(
            select(User).where((User.username == identifier) | (User.email == identifier)))
        print(user)
        if not user or not check_password_hash(user.password, password):
            errors.append("Invalid username/email or password")

        if not errors:
            # Add logic to log the user in and redirect to a different page
            login_user(user)
            return redirect(url_for('main.index'))

    return render_template('login.html', errors=errors)


@auth.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('main.index'))


@auth.route('/register', methods=['GET', 'POST'])
def register():
    errors = []
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        if repo.get_user_by_username_or_email(username, email):
            errors.append("Username or email already exists")
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        try:
            validators.username_validator(username)
            validators.email_validator(email)
            validators.password_validator(password)
            validators.password2_validator(password, confirm_password)
        except ValueError as e:
            errors.append(str(e))

        # print(username, email, password, confirm_password)

        if not errors:
            user = User(username=username, email=email, password=password)
            db.session.add(user)
            db.session.commit()
            # Add logic to redirect the user to a different page after successful registration
            return redirect(url_for('main.index'))

    return render_template('register.html', errors=errors)
