"""
Profile Forms
"""

from datetime import date

from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField
from wtforms import (
    DateField,
    PasswordField,
    StringField,
    SubmitField
)
from wtforms.validators import (
    DataRequired,
    EqualTo,
    Length,
    Optional,
    ValidationError
)


class ProfileForm(FlaskForm):
    """
    User profile update form.
    """

    full_name = StringField(
        "Full Name",
        validators=[
            DataRequired(),
            Length(min=3, max=100)
        ]
    )

    phone = StringField(
        "Phone Number",
        validators=[
            DataRequired(),
            Length(min=10, max=20)
        ]
    )

    date_of_birth = DateField(
        "Date of Birth",
        validators=[
            Optional()
        ]
    )

    occupation = StringField(
        "Occupation",
        validators=[
            Optional(),
            Length(max=100)
        ]
    )

    emergency_contact = StringField(
        "Emergency Contact",
        validators=[
            Optional(),
            Length(max=20)
        ]
    )

    profile_picture = FileField(
        "Profile Picture",
        validators=[
            FileAllowed(
                ["jpg", "jpeg", "png", "webp"],
                "Only JPG, JPEG, PNG and WEBP images are allowed."
            )
        ]
    )

    submit = SubmitField("Save Changes")

    def validate_date_of_birth(self, field):
        """
        Ensure the date of birth is not in the future.
        """

        if field.data and field.data > date.today():
            raise ValidationError(
                "Date of birth cannot be in the future."
            )


class ChangePasswordForm(FlaskForm):
    """
    Change password form.
    """

    current_password = PasswordField(
        "Current Password",
        validators=[
            DataRequired()
        ]
    )

    new_password = PasswordField(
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
                "new_password",
                message="Passwords must match."
            )
        ]
    )

    submit = SubmitField(
        "Change Password"
    )