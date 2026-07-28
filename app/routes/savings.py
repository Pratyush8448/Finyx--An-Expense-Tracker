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

from app.forms.savings_form import SavingsForm
from app.services.savings_service import SavingsService


savings_bp = Blueprint(
    "savings",
    __name__
)

@savings_bp.route("/")
@login_required
def list_savings():

    savings = SavingsService.get_savings(
        current_user.id
    )

    total_invested = SavingsService.total_invested(
        current_user.id
    )

    total_current = SavingsService.total_savings(
        current_user.id
    )

    total_profit = SavingsService.total_profit(
        current_user.id
    )

    return render_template(

        "savings/list.html",

        savings=savings,

        total_invested=total_invested,

        total_current=total_current,

        total_profit=total_profit

    )

@savings_bp.route(
    "/add",
    methods=["GET", "POST"]
)
@login_required
def add_saving():

    form = SavingsForm()

    if form.validate_on_submit():

        SavingsService.create_saving(

            current_user.id,

            form

        )

        flash(
            "Saving added successfully.",
            "success"
        )

        return redirect(
            url_for(
                "savings.list_savings"
            )
        )

    return render_template(

        "savings/add.html",

        form=form

    )

@savings_bp.route(
    "/edit/<int:saving_id>",
    methods=["GET", "POST"]
)
@login_required
def edit_saving(
    saving_id
):

    saving = SavingsService.get_saving(

        current_user.id,

        saving_id

    )

    if not saving:

        flash(
            "Saving not found.",
            "danger"
        )

        return redirect(
            url_for(
                "savings.list_savings"
            )
        )

    form = SavingsForm(
        obj=saving
    )

    if form.validate_on_submit():

        SavingsService.update_saving(

            saving,

            form

        )

        flash(
            "Saving updated successfully.",
            "success"
        )

        return redirect(
            url_for(
                "savings.list_savings"
            )
        )

    return render_template(

        "savings/edit.html",

        form=form

    )

@savings_bp.route(
    "/delete/<int:saving_id>"
)
@login_required
def delete_saving(
    saving_id
):

    saving = SavingsService.get_saving(

        current_user.id,

        saving_id

    )

    if not saving:

        flash(
            "Saving not found.",
            "danger"
        )

    else:

        SavingsService.delete_saving(
            saving
        )

        flash(
            "Saving deleted successfully.",
            "success"
        )

    return redirect(
        url_for(
            "savings.list_savings"
        )
    )