from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    url_for
)
from flask import request

from flask import session
from datetime import datetime
from app.services.monthly_finance_service import MonthlyFinanceService


from flask_login import (
    current_user,
    login_required
)

from app.forms.monthly_budget_forms import MonthlyBudgetForm
from app.models import Category, MonthlyBudget, Savings
from app.services.monthly_budget_service import MonthlyBudgetService
from app.services.monthly_closure_service import (
    MonthlyClosureService
)

monthly_budget_bp = Blueprint(
    "monthly_budget",
    __name__
)


@monthly_budget_bp.route("/")
@login_required
def list_budgets():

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

    budgets = MonthlyBudgetService.get_budgets(
        current_user.id,
        selected_year,
        selected_month
    )

    all_budgets = MonthlyBudget.query.filter_by(
        user_id=current_user.id
    ).all()


    total_allocated = MonthlyBudgetService.total_allocated_budget(
    current_user.id,
    selected_year,
    selected_month
    )


    return render_template(
        "monthly_budget/list.html",
        finance=finance,
        budgets=budgets,
        total_allocated=total_allocated
    )


@monthly_budget_bp.route(
    "/add",
    methods=["GET", "POST"]
)
@login_required
def add_budget():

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

    form = MonthlyBudgetForm()

    if not form.is_submitted():
        form.year.data = selected_year
        form.month.data = selected_month

    categories = Category.query.filter_by(
        user_id=current_user.id
    ).order_by(Category.name).all()

    form.category.choices = [
        (category.id, category.name)
        for category in categories
    ]

    if form.validate_on_submit():

        if MonthlyBudgetService.budget_exists(
            current_user.id,
            form.category.data,
            form.year.data,
            form.month.data
        ):

            flash(
                "Budget already exists for this category.",
                "warning"
            )

            return redirect(
                url_for("monthly_budget.add_budget")
            )

        MonthlyBudgetService.create_budget(
            current_user.id,
            form
        )

        flash(
            "Budget created successfully.",
            "success"
        )

        return redirect(
            url_for("monthly_budget.list_budgets")
        )

    return render_template(
        "monthly_budget/add.html",
        form=form
    )


@monthly_budget_bp.route(
    "/edit/<int:budget_id>",
    methods=["GET", "POST"]
)
@login_required
def edit_budget(budget_id):

    budget = MonthlyBudget.query.get_or_404(
        budget_id
    )

    if budget.user_id != current_user.id:

        flash(
            "Unauthorized access.",
            "danger"
        )

        return redirect(
            url_for("monthly_budget.list_budgets")
        )

    form = MonthlyBudgetForm(obj=budget)

    if request.method == "GET":
        form.year.data = budget.year
        form.month.data = budget.month
        form.category.data = budget.category_id

    categories = Category.query.filter_by(
        user_id=current_user.id
    ).order_by(Category.name).all()

    form.category.choices = [
        (category.id, category.name)
        for category in categories
    ]

    if form.validate_on_submit():
        print("Form validated")
        MonthlyBudgetService.update_budget(budget, form)

        flash("Budget updated successfully.", "success")
        return redirect(url_for("monthly_budget.list_budgets"))

        print(form.errors)

        MonthlyBudgetService.update_budget(
            budget,
            form
        )

        flash(
            "Budget updated successfully.",
            "success"
        )

        return redirect(
            url_for("monthly_budget.list_budgets")
        )

    return render_template(
        "monthly_budget/edit.html",
        form=form,
        budget=budget
    )


@monthly_budget_bp.route(
    "/delete/<int:budget_id>"
)
@login_required
def delete_budget(budget_id):

    budget = MonthlyBudget.query.get_or_404(
        budget_id
    )

    if budget.user_id != current_user.id:

        flash(
            "Unauthorized access.",
            "danger"
        )

        return redirect(
            url_for("monthly_budget.list_budgets")
        )

    MonthlyBudgetService.delete_budget(
        budget
    )

    flash(
        "Budget deleted successfully.",
        "success"
    )

    return redirect(
        url_for("monthly_budget.list_budgets")
    )


@monthly_budget_bp.route(
    "/close",
    methods=["GET"]
)
@login_required
def close_month():

    today = datetime.now()

    selected_year = session.get(
        "selected_year",
        today.year
    )

    selected_month = session.get(
        "selected_month",
        today.month
    )

    success, result = MonthlyClosureService.close_month(
        current_user.id,
        selected_year,
        selected_month
    )

    if not success:

        flash(
            result,
            "warning"
        )

        return redirect(
            url_for("monthly_budget.list_budgets")
        )

    savings_accounts = Savings.query.filter_by(
        user_id=current_user.id
    ).all()

    return render_template(
        "monthly_budget/close_month.html",
        summary=result,
        savings_accounts=savings_accounts
    )


@monthly_budget_bp.route(
    "/close/confirm",
    methods=["POST"]
)
@login_required
def confirm_close_month():

    today = datetime.now()

    selected_year = session.get(
        "selected_year",
        today.year
    )

    selected_month = session.get(
        "selected_month",
        today.month
    )

    savings_id = request.form.get(
        "savings_id",
        type=int
    )

    success, message = MonthlyClosureService.confirm_close_month(
        user_id=current_user.id,
        year=selected_year,
        month=selected_month
    )

    flash(
        message,
        "success" if success else "danger"
    )

    return redirect(
        url_for("monthly_budget.list_budgets")
    )