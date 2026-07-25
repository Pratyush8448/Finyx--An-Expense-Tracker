from flask import Blueprint

auth_bp = Blueprint(
    "auth",
    __name__
)


"""
Authentication Routes
"""

from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    url_for
)
from flask_login import current_user, login_required
from flask_limiter.util import get_remote_address

from app.extensions import limiter
from app.forms.auth_forms import (
    ForgotPasswordForm,
    LoginForm,
    RegisterForm,
    ResetPasswordForm
)
from app.services.auth_service import AuthService
from app.services.profile_service import ProfileService


auth_bp = Blueprint(
    "auth",
    __name__
)


# ==========================================================
# Register
# ==========================================================

@auth_bp.route("/register", methods=["GET", "POST"])
def register():

    if current_user.is_authenticated:
        return redirect(url_for("dashboard.home"))

    form = RegisterForm()

    if form.validate_on_submit():

        AuthService.register_user(form)

        flash(
            "Registration successful. Please login.",
            "success"
        )

        return redirect(url_for("auth.login"))

    return render_template(
        "auth/register.html",
        form=form
    )


# ==========================================================
# Login
# ==========================================================

@auth_bp.route("/login", methods=["GET", "POST"])
@limiter.limit(
    "5 per minute",
    key_func=get_remote_address
)
def login():

    if current_user.is_authenticated:
        return redirect(url_for("dashboard.home"))

    form = LoginForm()

    if form.validate_on_submit():

        user, error = AuthService.authenticate_user(form)

        if user:

            flash(
                f"Welcome back, {user.username}!",
                "success"
            )

            next_page = request.args.get("next")

            if not ProfileService.is_profile_complete():

                return redirect(
                    url_for("profile.edit_profile")
                )

            return redirect(
                next_page or
                url_for("dashboard.home")
            )

        flash(error, "danger")

    return render_template(
        "auth/login.html",
        form=form
    )


# ==========================================================
# Logout
# ==========================================================

@auth_bp.route("/logout")
@login_required
def logout():
    """
    Logout the current user.
    """

    AuthService.logout_current_user()

    flash(
        "You have been logged out successfully.",
        "success"
    )

    return redirect(
        url_for("auth.login")
    )


# ==========================================================
# Forgot Password
# ==========================================================

@auth_bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():

    form = ForgotPasswordForm()

    if form.validate_on_submit():

        flash(
            "Password reset functionality will be implemented soon.",
            "info"
        )

        return redirect(
            url_for("auth.login")
        )

    return render_template(
        "auth/forgot_password.html",
        form=form
    )


# ==========================================================
# Reset Password
# ==========================================================

@auth_bp.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):

    form = ResetPasswordForm()

    if form.validate_on_submit():

        flash(
            "Password reset functionality will be implemented soon.",
            "success"
        )

        return redirect(
            url_for("auth.login")
        )

    return render_template(
        "auth/reset_password.html",
        form=form,
        token=token
    )