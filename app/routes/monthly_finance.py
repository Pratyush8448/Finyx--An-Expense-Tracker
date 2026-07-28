from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    url_for
)

from flask_login import (
    current_user,
    login_required
)

from app.forms.monthly_finance_forms import MonthlyFinanceForm
from app.models import MonthlyFinance
from app.services.monthly_finance_service import MonthlyFinanceService


monthly_finance_bp = Blueprint(
    "monthly_finance",
    __name__
)


@monthly_finance_bp.route("/")
@login_required
def view():

    finances = MonthlyFinance.query.filter_by(
        user_id=current_user.id
    ).order_by(
        MonthlyFinance.year.desc(),
        MonthlyFinance.month.desc()
    ).all()

    return render_template(
        "monthly_finance/view.html",
        finances=finances
    )


@monthly_finance_bp.route("/setup", methods=["GET", "POST"])
@login_required
def setup():

    form = MonthlyFinanceForm()

    if form.validate_on_submit():

        existing = MonthlyFinanceService.month_exists(
            current_user.id,
            form.year.data,
            form.month.data
        )

        if existing:

            flash(
                "Monthly finance already exists.",
                "warning"
            )

            return redirect(
                url_for("monthly_finance.view")
            )

        MonthlyFinanceService.create_month(
            current_user.id,
            form
        )

        flash(
            "Monthly finance created successfully.",
            "success"
        )

        return redirect(
            url_for("monthly_finance.view")
        )

    return render_template(
        "monthly_finance/setup.html",
        form=form
    )


@monthly_finance_bp.route(
    "/edit/<int:finance_id>",
    methods=["GET", "POST"]
)
@login_required
def edit(finance_id):

    finance = MonthlyFinance.query.get_or_404(
        finance_id
    )

    if finance.user_id != current_user.id:

        flash(
            "Unauthorized access.",
            "danger"
        )

        return redirect(
            url_for("monthly_finance.view")
        )

    form = MonthlyFinanceForm(obj=finance)

    if form.validate_on_submit():

        MonthlyFinanceService.update_month(
            finance,
            form
        )

        flash(
            "Monthly finance updated successfully.",
            "success"
        )

        return redirect(
            url_for("monthly_finance.view")
        )

    return render_template(
        "monthly_finance/edit.html",
        form=form,
        finance=finance
    )

from flask import session

@monthly_finance_bp.route("/select/<int:year>/<int:month>")
@login_required
def select_month(year, month):

    finance = MonthlyFinanceService.get_month(
        current_user.id,
        year,
        month
    )

    if not finance:
        flash("Monthly plan not found.", "warning")
        return redirect(url_for("monthly_finance.view"))

    session["selected_year"] = year
    session["selected_month"] = month

    flash("Current period changed.", "success")

    return redirect(url_for("dashboard.home"))