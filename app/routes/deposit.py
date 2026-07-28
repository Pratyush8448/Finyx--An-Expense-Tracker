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

from app.forms.deposit_form import DepositForm
from app.services.deposit_service import DepositService


deposit_bp = Blueprint(
    "deposit",
    __name__
)

@deposit_bp.route("/")
@login_required
def list_deposits():

    deposits = DepositService.get_deposits(
        current_user.id
    )

    total_principal = DepositService.total_principal(
        current_user.id
    )

    total_current_value = (
        DepositService.total_current_value(
            current_user.id
        )
    )

    total_maturity_value = (
        DepositService.total_maturity_value(
            current_user.id
        )
    )

    total_rd_monthly = (
        DepositService.total_rd_monthly(
            current_user.id
        )
    )

    return render_template(

        "deposit/list.html",

        deposits=deposits,

        total_principal=total_principal,

        total_current_value=total_current_value,

        total_maturity_value=total_maturity_value,

        total_rd_monthly=total_rd_monthly

    )


@deposit_bp.route(
    "/add",
    methods=["GET", "POST"]
)
@login_required
def add_deposit():

    form = DepositForm()

    if form.validate_on_submit():

        DepositService.create_deposit(

            current_user.id,

            form

        )

        flash(
            "Deposit added successfully.",
            "success"
        )

        return redirect(
            url_for(
                "deposit.list_deposits"
            )
        )

    return render_template(

        "deposit/add.html",

        form=form

    )


@deposit_bp.route(
    "/edit/<int:deposit_id>",
    methods=["GET", "POST"]
)
@login_required
def edit_deposit(
    deposit_id
):

    deposit = DepositService.get_deposit(

        current_user.id,

        deposit_id

    )

    if not deposit:

        flash(
            "Deposit not found.",
            "danger"
        )

        return redirect(
            url_for(
                "deposit.list_deposits"
            )
        )

    form = DepositForm(
        obj=deposit
    )

    if (
        deposit.deposit_type
    ):

        form.deposit_type.data = (
            deposit.deposit_type.name
        )

    if form.validate_on_submit():

        DepositService.update_deposit(

            deposit,

            form

        )

        flash(
            "Deposit updated successfully.",
            "success"
        )

        return redirect(
            url_for(
                "deposit.list_deposits"
            )
        )

    return render_template(

        "deposit/edit.html",

        form=form

    )

@deposit_bp.route(
    "/delete/<int:deposit_id>"
)
@login_required
def delete_deposit(
    deposit_id
):

    deposit = DepositService.get_deposit(

        current_user.id,

        deposit_id

    )

    if not deposit:

        flash(
            "Deposit not found.",
            "danger"
        )

    else:

        DepositService.delete_deposit(
            deposit
        )

        flash(
            "Deposit deleted successfully.",
            "success"
        )

    return redirect(
        url_for(
            "deposit.list_deposits"
        )
    )