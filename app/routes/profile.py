from flask import Blueprint

profile_bp = Blueprint(
    "profile",
    __name__
)



"""
Profile Routes
"""

from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    url_for
)
from flask_login import login_required

from app.forms.profile_forms import (
    ChangePasswordForm,
    ProfileForm
)
from app.services.profile_service import ProfileService


profile_bp = Blueprint(
    "profile",
    __name__
)


# ==========================================================
# View Profile
# ==========================================================

@profile_bp.route("/profile")
@login_required
def view_profile():
    """
    Display the current user's profile.
    """

    profile = ProfileService.get_profile()

    return render_template(
        "profile/profile.html",
        profile=profile
    )


# ==========================================================
# Edit Profile
# ==========================================================

@profile_bp.route(
    "/profile/edit",
    methods=["GET", "POST"]
)
@login_required
def edit_profile():
    """
    Update the user's profile.
    """

    profile = ProfileService.get_profile()

    form = ProfileForm(obj=profile)

    if form.validate_on_submit():

        ProfileService.update_profile(form)

        flash(
            "Profile updated successfully.",
            "success"
        )

        return redirect(
            url_for("profile.view_profile")
        )

    return render_template(
        "profile/edit_profile.html",
        form=form,
        profile=profile
    )


# ==========================================================
# Change Password
# ==========================================================

@profile_bp.route(
    "/profile/change-password",
    methods=["GET", "POST"]
)
@login_required
def change_password():
    """
    Change the user's password.
    """

    form = ChangePasswordForm()

    if form.validate_on_submit():

        changed = ProfileService.change_password(form)

        if changed:

            flash(
                "Password changed successfully.",
                "success"
            )

            return redirect(
                url_for("profile.view_profile")
            )

        flash(
            "Current password is incorrect.",
            "danger"
        )

    return render_template(
        "profile/change_password.html",
        form=form
    )