from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    flash,
)

from flask_login import (
    login_required,
    current_user,
)

from app.extensions import db
from app.forms.income_forms import IncomeForm
from app.models import Income, Category

income_bp = Blueprint(
    "income",
    __name__
)


@income_bp.route("/add", methods=["GET", "POST"])
@login_required
def add_income():

    form = IncomeForm()

    if form.validate_on_submit():

        others_category = Category.query.filter_by(
            user_id=current_user.id,
            name="Other"
        ).first()

        if others_category is None:
            flash(
                "Default 'Others' category not found.",
                "danger"
            )
            return redirect(
                url_for("dashboard.home")
            )

        income = Income(
            user_id=current_user.id,
            category_id=others_category.id,
            amount=form.amount.data,
            date=form.date.data,
            source=form.source.data,
            notes=form.notes.data,
        )

        db.session.add(income)
        db.session.commit()

        flash(
            "Income added successfully.",
            "success"
        )

        return redirect(
            url_for("dashboard.home")
        )

    return render_template(
        "income/add_income.html",
        form=form
    )