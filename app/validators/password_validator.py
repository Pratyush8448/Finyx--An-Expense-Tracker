"""
Custom Password Strength Validator.
"""

import re

from wtforms.validators import ValidationError


class PasswordStrength:
    """
    Validates password strength.

    Requirements:
    - Minimum 10 characters
    - At least one uppercase letter
    - At least one lowercase letter
    - At least one digit
    - At least one special character
    """

    def __call__(self, form, field):
        password = field.data

        if len(password) < 10:
            raise ValidationError(
                "Password must be at least 10 characters long."
            )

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

        if not re.search(
            r"[!@#$%^&*(),.?\":{}|<>_\-+=~`/\\[\]]",
            password
        ):
            raise ValidationError(
                "Password must contain at least one special character."
            )