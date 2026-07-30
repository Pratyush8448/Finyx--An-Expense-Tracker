from datetime import datetime
from decimal import Decimal
import calendar
from app.extensions import db
from app.models import (
    Category,
    Expense,
    MonthlyBudget,
    MonthlyFinance
)


class DashboardService:
    """
    Handles all dashboard calculations.
    """

    @staticmethod
    def get_current_month_finance(user_id):
        """
        Return the current month's finance record.
        """

        today = datetime.now()

        return MonthlyFinance.query.filter_by(
            user_id=user_id,
            year=today.year,
            month=today.month
        ).first()

    @staticmethod
    def get_dashboard_summary(user_id,month,year):
        """
        Returns the summary cards displayed on the dashboard.
        """

        finance = MonthlyFinance.query.filter_by(
            user_id=user_id,
            month=month,
            year=year
        ).first()

        if finance is None:
            return None

        budgets = MonthlyBudget.query.filter_by(
            user_id=user_id,
            year=finance.year,
            month=finance.month
        ).all()

        allocated_budget = sum(
            budget.allocated_amount
            for budget in budgets
        )

        expenses = Expense.query.filter(
            Expense.user_id == user_id,
            db.extract("year", Expense.expense_date) == year,
            db.extract("month", Expense.expense_date) == month
        ).all()

        print("=" * 60)
        print("Dashboard Expense Query")

        for e in expenses:
            print(
                e.id,
                e.expense_date,
                e.amount
            )

        print("Total Retrieved:", len(expenses))
        print("=" * 60)

        total_expense = sum(
            expense.amount
            for expense in expenses
        )

        available_budget = (
            finance.monthly_income -
            finance.target_savings
        )

        remaining_budget = (
            available_budget -
            total_expense
        )


        return {

            "finance": finance,

            "monthly_income": finance.monthly_income,

            "target_savings": finance.target_savings,

            "available_budget": available_budget,

            "allocated_budget": allocated_budget,

            "total_expense": total_expense,

            "remaining_budget": remaining_budget

        }

    @staticmethod
    def get_category_statistics(
        user_id,
        month,
        year
    ):
        """
        Returns statistics for every category.
        """

        finance = MonthlyFinance.query.filter_by(
            user_id=user_id,
            month=month,
            year=year
        ).first()

        if finance is None:
            return []


        today = datetime.now()

        if (
            year == today.year and
            month == today.month
        ):
            days_elapsed = today.day
        else:
            import calendar

            days_elapsed = calendar.monthrange(
                year,
                month
            )[1]

        categories = Category.query.filter_by(
            user_id=user_id
        ).order_by(
            Category.name
        ).all()

        statistics = []

        for category in categories:

            budget = MonthlyBudget.query.filter_by(
                user_id=user_id,
                category_id=category.id,
                year=finance.year,
                month=finance.month
            ).first()

            allocated = (
                budget.allocated_amount
                if budget
                else Decimal("0.00")
            )

            expenses = Expense.query.filter(
                Expense.user_id == user_id,
                Expense.category_id == category.id,
                db.extract(
                    "year",
                    Expense.expense_date
                ) == year,
                db.extract(
                    "month",
                    Expense.expense_date
                ) == month
            ).all()

            spent = sum(
                expense.amount
                for expense in expenses
            )

            remaining = allocated - spent

            percentage = 0

            if allocated > 0:

                percentage = round(
                    (spent / allocated) * 100,
                    2
                )

            if percentage < 80:

                status = "On Track"

            elif percentage <= 100:

                status = "Warning"

            else:

                status = "Overspent"

            daily_average = Decimal("0.00")

            if days_elapsed > 0:

                daily_average = round(
                    spent / days_elapsed,
                    2
                )

            statistics.append({

                "category": category,

                "budget": allocated,

                "spent": spent,

                "remaining": remaining,

                "percentage": percentage,

                "status": status,

                "daily_average": daily_average

            })

        return statistics


    @staticmethod
    def get_recent_expenses(
            user_id,
            month,
            year,
            limit=5
        ):
        """
        Return the most recent expenses.
        """
        start_date = datetime(
            year,
            month,
            1
        )

        end_date = datetime(
            year + (month // 12),
            (month % 12) + 1,
            1
        )

        return (
            Expense.query.filter(
                Expense.user_id == user_id,
                Expense.expense_date >= start_date,
                Expense.expense_date < end_date
            )
            .order_by(
                Expense.expense_date.desc(),
                Expense.created_at.desc()
            )
            .limit(limit)
            .all()
        )

    @staticmethod
    def get_budget_alerts(
            user_id,
            month,
            year
        ):
        """
        Generate budget alerts.
        """

        alerts = []

        statistics = DashboardService.get_category_statistics(
            user_id, month, year
        )

        for item in statistics:

            if item["percentage"] >= 100:

                alerts.append({

                    "type": "danger",

                    "message": (
                        f"{item['category'].name} budget exceeded "
                        f"by ₹{abs(item['remaining'])}"
                    )

                })

            elif item["percentage"] >= 80:

                alerts.append({

                    "type": "warning",

                    "message": (
                        f"{item['category'].name} budget is "
                        f"{item['percentage']}% used."
                    )

                })

        return alerts