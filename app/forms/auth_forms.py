"""
Authentication Forms
"""

import re

from flask_wtf import FlaskForm
from wtforms import (
    BooleanField,
    EmailField,
    PasswordField,
    StringField,
    SubmitField
)
from wtforms.validators import (
    DataRequired,
    Email,
    EqualTo,
    Length,
    ValidationError
)

from app.models import User


class RegisterForm(FlaskForm):
    """
    User Registration Form.
    """

    username = StringField(
        "Username",
        validators=[
            DataRequired(),
            Length(min=3, max=30)
        ]
    )

    email = EmailField(
        "Email",
        validators=[
            DataRequired(),
            Email(),
            Length(max=120)
        ]
    )

    password = PasswordField(
        "Password",
        validators=[
            DataRequired(),
            Length(min=10, max=128)
        ]
    )

    confirm_password = PasswordField(
        "Confirm Password",
        validators=[
            DataRequired(),
            EqualTo(
                "password",
                message="Passwords must match."
            )
        ]
    )

    submit = SubmitField("Register")

    # ---------------------------------------------------------
    # Custom Validators
    # ---------------------------------------------------------

    def validate_username(self, field):
        """
        Ensure username is unique.
        """

        user = User.query.filter_by(
            username=field.data.strip()
        ).first()

        if user:
            raise ValidationError(
                "Username already exists."
            )

    def validate_email(self, field):
        """
        Ensure email is unique.
        """

        user = User.query.filter_by(
            email=field.data.lower().strip()
        ).first()

        if user:
            raise ValidationError(
                "Email already registered."
            )

    def validate_password(self, field):
        """
        Validate password strength.
        """

        password = field.data

        if not re.search(r"[A-Z]", password):
            raise ValidationError(
                "Password must contain at least one uppercase letter."
            )

        if not re.search(r"[a-z]", password):
            raise ValidationError(
                "Password must contain at least one lowercase letter."
            )

        if not re.search(r"\d", password):
            raise ValidationError(
                "Password must contain at least one number."
            )

        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
            raise ValidationError(
                "Password must contain at least one special character."
            )


class LoginForm(FlaskForm):
    """
    User Login Form.
    """

    email = EmailField(
        "Email",
        validators=[
            DataRequired(),
            Email()
        ]
    )

    password = PasswordField(
        "Password",
        validators=[
            DataRequired()
        ]
    )

    remember_me = BooleanField(
        "Remember Me"
    )

    submit = SubmitField(
        "Login"
    )


class ForgotPasswordForm(FlaskForm):
    """
    Forgot Password Form.
    """

    email = EmailField(
        "Email",
        validators=[
            DataRequired(),
            Email()
        ]
    )

    submit = SubmitField(
        "Send Reset Link"
    )


class ResetPasswordForm(FlaskForm):
    """
    Reset Password Form.
    """

    password = PasswordField(
        "New Password",
        validators=[
            DataRequired(),
            Length(min=10, max=128)
        ]
    )

    confirm_password = PasswordField(
        "Confirm Password",
        validators=[
            DataRequired(),
            EqualTo(
                "password",
                message="Passwords must match."
            )
        ]
    )

    submit = SubmitField(
        "Reset Password"
    )

    def validate_password(self, field):
        """
        Validate password strength.
        """

        password = field.data

        if not re.search(r"[A-Z]", password):
            raise ValidationError(
                "Password must contain at least one uppercase letter."
            )

        if not re.search(r"[a-z]", password):
            raise ValidationError(
                "Password must contain at least one lowercase letter."
            )

        if not re.search(r"\d", password):
            raise ValidationError(
                "Password must contain at least one number."
            )

        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
            raise ValidationError(
                "Password must contain at least one special character."
            )