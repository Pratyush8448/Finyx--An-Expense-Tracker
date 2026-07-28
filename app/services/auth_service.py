"""
Authentication Service

Contains all business logic related to authentication.
"""

from datetime import UTC, datetime

from flask_login import login_user, logout_user

from app.extensions import db
from app.models import User
from app.services.category_service import CategoryService


class AuthService:
    """
    Handles authentication operations.
    """

    @staticmethod
    def register_user(form):
        """
        Register a new user.
        """

        user = User(
            username=form.username.data.strip(),
            email=form.email.data.lower().strip()
        )

        user.set_password(form.password.data)

        db.session.add(user)
        db.session.commit()

        CategoryService.create_default_categories(
            user.id
        )

        return user

    @staticmethod
    def authenticate_user(form):
        """
        Authenticate a user.
        """

        user = User.query.filter_by(
            email=form.email.data.lower().strip()
        ).first()

        if user is None:
            return None, "Invalid email or password."

        if user.is_account_locked:
            return (
                None,
                "Your account has been locked for 15 minutes due to multiple failed login attempts."
            )

        if not user.check_password(form.password.data):

            user.increment_login_attempts()

            db.session.commit()

            remaining = max(
                0,
                5 - user.failed_login_attempts
            )

            if user.is_account_locked:
                return (
                    None,
                    "Account locked for 15 minutes."
                )

            return (
                None,
                f"Invalid credentials. {remaining} attempt(s) remaining."
            )

        user.reset_login_attempts()

        user.last_login = datetime.now(UTC)

        db.session.commit()

        login_user(
            user,
            remember=form.remember_me.data
        )

        return (
            user,
            None
        )

    @staticmethod
    def logout_current_user():
        """
        Logout current user.
        """

        logout_user()