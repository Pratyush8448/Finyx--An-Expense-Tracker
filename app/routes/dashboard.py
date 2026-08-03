from datetime import datetime
from flask import (
    Blueprint,
    render_template,
    session
)
from flask_login import (
    current_user,
    login_required
)

from app.services.dashboard_service import DashboardService
from app.services.monthly_finance_service import MonthlyFinanceService


dashboard_bp = Blueprint(
    "dashboard",
    __name__
)


@dashboard_bp.route("/")
@login_required
def home():

    from flask import session, request
    from datetime import datetime

    today = datetime.now()

    selected_month = request.args.get(
        "month",
        type=int
    )

    selected_year = request.args.get(
        "year",
        type=int
    )

    if selected_month and selected_year:
        session["selected_month"] = selected_month
        session["selected_year"] = selected_year
    else:
        selected_month = session.get(
            "selected_month",
            today.month
        )

        selected_year = session.get(
            "selected_year",
            today.year
        )

    finance = MonthlyFinanceService.get_month(
        current_user.id,
        selected_year,
        selected_month
    )

    summary = DashboardService.get_dashboard_summary(
        current_user.id,
        selected_month,
        selected_year
    )

    category_statistics = DashboardService.get_category_statistics(
        current_user.id,
        selected_month,
        selected_year
    )

    recent_expenses = DashboardService.get_recent_expenses(
        current_user.id,
        selected_month,
        selected_year
    )

    budget_alerts = DashboardService.get_budget_alerts(
        current_user.id,
        selected_month,
        selected_year
    )

    daily_stats = DashboardService.get_daily_statistics(
        current_user.id,
        selected_month,
        selected_year
    )

    daily_history = DashboardService.get_daily_expense_history(
        current_user.id,
        selected_month,
        selected_year
    )

    return render_template(
        "dashboard/home.html",
        finance=finance,
        summary=summary,
        category_statistics=category_statistics,
        recent_expenses=recent_expenses,
        budget_alerts=budget_alerts,
        daily_stats=daily_stats,
        selected_month=selected_month,
        selected_year=selected_year,
        daily_history=daily_history
    )