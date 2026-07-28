from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    url_for
)

from flask_login import (
    current_user,
    login_required
)

from app.forms.recurring_expense_form import (
    RecurringExpenseForm
)

from app.models import (
    Category,
    ExpenseFrequency
)

from app.services.recurring_expense_service import (
    RecurringExpenseService
)


recurring_expense_bp = Blueprint(
    "recurring_expense",
    __name__
)

@recurring_expense_bp.route("/")
@login_required
def list_recurring_expenses():

    recurring_expenses = (
        RecurringExpenseService.get_recurring_expenses(
            current_user.id
        )
    )

    return render_template(
        "recurring_expense/list.html",
        recurring_expenses=recurring_expenses
    )

@recurring_expense_bp.route(
    "/add",
    methods=["GET", "POST"]
)
@login_required
def add_recurring_expense():

    form = RecurringExpenseForm()

    categories = Category.query.filter_by(
        user_id=current_user.id
    ).order_by(
        Category.name
    ).all()

    form.category.choices = [

        (category.id, category.name)

        for category in categories

    ]

    if form.validate_on_submit():

        RecurringExpenseService.create_recurring_expense(

            current_user.id,

            form

        )

        flash(
            "Recurring expense added successfully.",
            "success"
        )

        return redirect(
            url_for(
                "recurring_expense.list_recurring_expenses"
            )
        )

    return render_template(
        "recurring_expense/add.html",
        form=form
    )

@recurring_expense_bp.route(
    "/edit/<int:recurring_expense_id>",
    methods=["GET", "POST"]
)
@login_required
def edit_recurring_expense(
    recurring_expense_id
):

    recurring_expense = (
        RecurringExpenseService.get_recurring_expense(
            current_user.id,
            recurring_expense_id
        )
    )

    if not recurring_expense:

        flash(
            "Recurring expense not found.",
            "danger"
        )

        return redirect(
            url_for(
                "recurring_expense.list_recurring_expenses"
            )
        )

    form = RecurringExpenseForm(
        obj=recurring_expense
    )

    categories = Category.query.filter_by(
        user_id=current_user.id
    ).order_by(
        Category.name
    ).all()

    form.category.choices = [

        (category.id, category.name)

        for category in categories

    ]

    if request.method == "GET":

        form.category.data = (
            recurring_expense.category_id
        )

        form.frequency.data = (
            recurring_expense.frequency.name
        )

    if form.validate_on_submit():

        RecurringExpenseService.update_recurring_expense(

            recurring_expense,

            form

        )

        flash(
            "Recurring expense updated.",
            "success"
        )

        return redirect(
            url_for(
                "recurring_expense.list_recurring_expenses"
            )
        )

    return render_template(
        "recurring_expense/edit.html",
        form=form
    )

@recurring_expense_bp.route(
    "/delete/<int:recurring_expense_id>"
)
@login_required
def delete_recurring_expense(
    recurring_expense_id
):

    recurring_expense = (
        RecurringExpenseService.get_recurring_expense(
            current_user.id,
            recurring_expense_id
        )
    )

    if not recurring_expense:

        flash(
            "Recurring expense not found.",
            "danger"
        )

    else:

        RecurringExpenseService.delete_recurring_expense(
            recurring_expense
        )

        flash(
            "Recurring expense deleted.",
            "success"
        )

    return redirect(
        url_for(
            "recurring_expense.list_recurring_expenses"
        )
    )

@recurring_expense_bp.route(
    "/toggle/<int:recurring_expense_id>"
)
@login_required
def toggle_recurring_expense(
    recurring_expense_id
):

    recurring_expense = (
        RecurringExpenseService.get_recurring_expense(
            current_user.id,
            recurring_expense_id
        )
    )

    if not recurring_expense:

        flash(
            "Recurring expense not found.",
            "danger"
        )

    else:

        RecurringExpenseService.toggle_status(
            recurring_expense
        )

        flash(
            "Recurring expense updated.",
            "success"
        )

    return redirect(
        url_for(
            "recurring_expense.list_recurring_expenses"
        )
    )