"""
Profile Service

Contains all business logic related to the user profile.
"""

from flask_login import current_user

from app.extensions import db
from app.models import Profile
from app.utils.file_upload import (
    delete_profile_picture,
    save_profile_picture
)


class ProfileService:
    """
    Handles all profile-related operations.
    """

    @staticmethod
    def get_profile():
        """
        Return the current user's profile.

        If the profile does not exist, create one automatically.
        """

        profile = Profile.query.filter_by(
            user_id=current_user.id
        ).first()

        if profile is None:

            profile = Profile(
                user_id=current_user.id
            )

            db.session.add(profile)
            db.session.commit()

        return profile

    @staticmethod
    def update_profile(form):
        """
        Update the current user's profile.
        """

        profile = ProfileService.get_profile()

        profile.full_name = form.full_name.data.strip()

        profile.phone = form.phone.data.strip()

        profile.date_of_birth = (
            form.date_of_birth.data
        )

        profile.occupation = (
            form.occupation.data.strip()
            if form.occupation.data
            else None
        )

        profile.emergency_contact = (
            form.emergency_contact.data.strip()
            if form.emergency_contact.data
            else None
        )

        if (
            form.profile_picture.data
            and form.profile_picture.data.filename
        ):

            delete_profile_picture(
                profile.profile_picture
            )

            filename = save_profile_picture(
                form.profile_picture.data
            )

            profile.profile_picture = filename

        db.session.commit()

        return profile

    @staticmethod
    def change_password(form):
        """
        Change the current user's password.
        """

        user = current_user

        if not user.check_password(
            form.current_password.data
        ):
            return False

        user.set_password(
            form.new_password.data
        )

        db.session.commit()

        return True


    @staticmethod
    def is_profile_complete() -> bool:
        """
        Check whether the current user's profile is complete.
        """

        profile = ProfileService.get_profile()

        return bool(
            profile.full_name
            and profile.phone
        )