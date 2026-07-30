from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    url_for
)

from flask import session
from datetime import datetime
from app.services.monthly_finance_service import MonthlyFinanceService

from flask_login import (
    current_user,
    login_required
)

from app.forms.expense_filter_form import ExpenseFilterForm
from app.models import Category, Expense, PaymentMethod

from app.forms.expense_forms import ExpenseForm
from app.models import (
    Category,
    Expense,
    PaymentMethod
)
from app.services.expense_service import ExpenseService


expense_bp = Blueprint(
    "expense",
    __name__
)


@expense_bp.route("/", methods=["GET", "POST"])
@login_required
def list_expenses():

    today = datetime.now()

    selected_year = session.get(
        "selected_year",
        today.year
    )

    selected_month = session.get(
        "selected_month",
        today.month
    )

    finance = MonthlyFinanceService.get_month(
        current_user.id,
        selected_year,
        selected_month
    )

    if not finance:

        flash(
            "Please setup Monthly Finance first.",
            "warning"
        )

        return redirect(
            url_for("monthly_finance.setup")
        )

    form = ExpenseFilterForm()

    categories = Category.query.filter_by(
        user_id=current_user.id
    ).order_by(
        Category.name
    ).all()

    form.category.choices = [

        (0, "All Categories")

    ] + [

        (category.id, category.name)

        for category in categories

    ]

    form.payment_method.choices = [

        ("", "All Payment Methods")

    ] + [

        (method.name, method.value)

        for method in PaymentMethod

    ]

    if form.validate_on_submit():

        expenses = ExpenseService.filter_expenses(

            current_user.id,

            form

        )

    else:

        expenses = ExpenseService.get_expenses(

            current_user.id,

            finance.year,

            finance.month

        )

    total_expense = sum(

        expense.amount

        for expense in expenses

    )


    return render_template(

        "expense/list.html",

        finance=finance,

        expenses=expenses,

        total_expense=total_expense,

        form=form

    )


@expense_bp.route(
    "/add",
    methods=["GET", "POST"]
)
@login_required
def add_expense():

    today = datetime.now()

    selected_year = session.get(
        "selected_year",
        today.year
    )

    selected_month = session.get(
        "selected_month",
        today.month
    )

    finance = MonthlyFinanceService.get_month(
        current_user.id,
        selected_year,
        selected_month
    )

    if not finance:

        flash(
            "Please setup Monthly Finance first.",
            "warning"
        )

        return redirect(
            url_for("monthly_finance.setup")
        )

    form = ExpenseForm()

    categories = Category.query.filter_by(
        user_id=current_user.id
    ).order_by(Category.name).all()

    form.category.choices = [
        (category.id, category.name)
        for category in categories
    ]

    if form.validate_on_submit():

        form.payment_method.data = PaymentMethod[
            form.payment_method.data
        ]

        ExpenseService.create_expense(
            current_user.id,
            form
        )

        flash(
            "Expense added successfully.",
            "success"
        )

        return redirect(
            url_for("expense.list_expenses")
        )

    return render_template(
        "expense/add.html",
        form=form
    )


@expense_bp.route(
    "/edit/<int:expense_id>",
    methods=["GET", "POST"]
)
@login_required
def edit_expense(expense_id):

    expense = Expense.query.get_or_404(
        expense_id
    )

    if expense.user_id != current_user.id:

        flash(
            "Unauthorized access.",
            "danger"
        )

        return redirect(
            url_for("expense.list_expenses")
        )

    # -----------------------------------
    # Check if month is locked
    # -----------------------------------

    finance = MonthlyFinanceService.get_month(
        current_user.id,
        expense.expense_date.year,
        expense.expense_date.month
    )

    if finance and finance.budget_locked:

        flash(
            "This month has already been closed.",
            "warning"
        )

        return redirect(
            url_for("expense.list_expenses")
        )

    form = ExpenseForm(obj=expense)

    categories = Category.query.filter_by(
        user_id=current_user.id
    ).order_by(
        Category.name
    ).all()

    form.category.choices = [
        (category.id, category.name)
        for category in categories
    ]

    if expense.payment_method:

        form.payment_method.data = (
            expense.payment_method.name
        )

    if form.validate_on_submit():

        form.payment_method.data = PaymentMethod[
            form.payment_method.data
        ]

        ExpenseService.update_expense(
            expense,
            form
        )

        flash(
            "Expense updated successfully.",
            "success"
        )

        return redirect(
            url_for("expense.list_expenses")
        )

    return render_template(
        "expense/edit.html",
        form=form
    )


@expense_bp.route(
    "/delete/<int:expense_id>"
)
@login_required
def delete_expense(expense_id):

    expense = Expense.query.get_or_404(
        expense_id
    )

    if expense.user_id != current_user.id:

        flash(
            "Unauthorized access.",
            "danger"
        )

        return redirect(
            url_for("expense.list_expenses")
        )

    # -----------------------------------
    # Check if month is locked
    # -----------------------------------

    finance = MonthlyFinanceService.get_month(
        current_user.id,
        expense.expense_date.year,
        expense.expense_date.month
    )

    if finance and finance.budget_locked:

        flash(
            "This month has already been closed.",
            "warning"
        )

        return redirect(
            url_for("expense.list_expenses")
        )

    ExpenseService.delete_expense(
        expense
    )

    flash(
        "Expense deleted successfully.",
        "success"
    )

    return redirect(
        url_for("expense.list_expenses")
    )