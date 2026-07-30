from decimal import Decimal
from datetime import date
from calendar import month_name
from sqlalchemy import func

from app.extensions import db
from app.models import (
    Expense,
    MonthlyBudget,
    MonthlyClosure,
    MonthlyFinance,
    Savings,
    SavingsTransaction
)


class MonthlyClosureService:

    @staticmethod
    def close_month(user_id, year, month):

        # -----------------------------------
        # Check if month is already closed
        # -----------------------------------

        already_closed = MonthlyClosure.query.filter_by(
            user_id=user_id,
            year=year,
            month=month
        ).first()

        if already_closed:
            return (
                False,
                "This month has already been closed."
            )

        # -----------------------------------
        # Check Monthly Finance
        # -----------------------------------

        finance = MonthlyFinance.query.filter_by(
            user_id=user_id,
            year=year,
            month=month
        ).first()

        if not finance:
            return (
                False,
                "Monthly Finance record not found."
            )

        # -----------------------------------
        # Check Monthly Budgets
        # -----------------------------------

        budgets = MonthlyBudget.query.filter_by(
            user_id=user_id,
            year=year,
            month=month
        ).all()

        if not budgets:
            return (
                False,
                "No budgets found for this month."
            )

        # -----------------------------------
        # Calculate Budget Summary
        # -----------------------------------

        total_budget = Decimal("0.00")
        total_expense = Decimal("0.00")
        unused_budget = Decimal("0.00")

        category_summary = []

        for budget in budgets:

            spent = (
                db.session.query(
                    func.coalesce(
                        func.sum(Expense.amount),
                        Decimal("0.00")
                    )
                )
                .filter(
                    Expense.user_id == user_id,
                    Expense.category_id == budget.category_id,
                    func.extract("year", Expense.expense_date) == year,
                    func.extract("month", Expense.expense_date) == month
                )
                .scalar()
                or Decimal("0.00")
            )

            remaining = budget.allocated_amount - spent

            total_budget += budget.allocated_amount
            total_expense += spent

            if remaining > 0:
                unused_budget += remaining

            category_summary.append(
                {
                    "category": budget.category.name,
                    "budget": budget.allocated_amount,
                    "spent": spent,
                    "remaining": remaining
                }
            )

        return (
            True,
            {
                "finance": finance,
                "year": year,
                "month": month,
                "total_budget": total_budget,
                "total_expense": total_expense,
                "unused_budget": unused_budget,
                "categories": category_summary
            }
        )

    @staticmethod
    def confirm_close_month(
        user_id,
        year,
        month
    ):

        success, summary = MonthlyClosureService.close_month(
            user_id,
            year,
            month
        )

        if not success:
            return (
                False,
                summary
            )

        try:

            savings = Savings(

                user_id=user_id,

                name=f"{month_name[month]} {year} Savings",

                type="Monthly Savings",

                amount=summary["unused_budget"],

                current_value=summary["unused_budget"],

                purchase_date=date.today(),

                notes=f"Automatically created after closing {month_name[month]} {year}"

            )

            db.session.add(savings)

            # -----------------------------------
            # Create Monthly Closure
            # -----------------------------------

            closure = MonthlyClosure(

                user_id=user_id,

                year=year,

                month=month,

                total_budget=summary["total_budget"],

                total_expense=summary["total_expense"],

                unused_budget=summary["unused_budget"],

                savings_added=summary["unused_budget"]

            )

            db.session.add(closure)

            # -----------------------------------
            # Lock Monthly Finance
            # -----------------------------------

            finance = summary["finance"]

            finance.budget_locked = True

            db.session.commit()

            return (
                True,
                "Month closed successfully."
            )

        except Exception as e:

            db.session.rollback()

            print(e)

            return (
                False,
                "Unable to close the month."
            )