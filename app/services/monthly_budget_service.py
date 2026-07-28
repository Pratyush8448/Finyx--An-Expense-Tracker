from datetime import datetime

from app.extensions import db
from app.models import MonthlyBudget, MonthlyFinance


class MonthlyBudgetService:
    """
    Handles Monthly Budget operations.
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
    def get_finance(user_id, year, month):
        return MonthlyFinance.query.filter_by(
            user_id=user_id,
            year=year,
            month=month
        ).first()

    @staticmethod
    def get_budgets(user_id, year, month):
        """
        Return all budgets for a specific month.
        """

        return MonthlyBudget.query.filter_by(
            user_id=user_id,
            year=year,
            month=month
        ).all()

    @staticmethod
    def budget_exists(user_id, category_id, year, month):
        """
        Check whether a budget already exists.
        """

        return MonthlyBudget.query.filter_by(
            user_id=user_id,
            category_id=category_id,
            year=year,
            month=month
        ).first()

    @staticmethod
    def total_allocated_budget(user_id, year, month):
        """
        Return total allocated budget for the month.
        """

        budgets = MonthlyBudget.query.filter_by(
            user_id=user_id,
            year=year,
            month=month
        ).all()

        return sum(
            budget.allocated_amount
            for budget in budgets
        )

    @staticmethod
    def can_allocate_budget(
        user_id,
        year,
        month,
        amount
    ):
        """
        Check whether a new budget can be allocated.
        """

        finance = MonthlyFinance.query.filter_by(
            user_id=user_id,
            year=year,
            month=month
        ).first()

        if not finance:
            return (
                False,
                "Monthly Finance not found."
            )

        available_budget = (
            finance.monthly_income -
            finance.target_savings
        )

        allocated_budget = (
            MonthlyBudgetService.total_allocated_budget(
                user_id,
                year,
                month
            )
        )

        if allocated_budget + amount > available_budget:

            remaining = (
                available_budget -
                allocated_budget
            )

            return (
                False,
                f"You only have ₹{remaining:.2f} left to allocate."
            )

        return (
            True,
            "Budget allocation allowed."
        )

    @staticmethod
    def can_update_budget(
        budget,
        new_amount
    ):
        """
        Validate budget update.
        """

        finance = MonthlyFinance.query.filter_by(
            user_id=budget.user_id,
            year=budget.year,
            month=budget.month
        ).first()

        if not finance:
            return (
                False,
                "Monthly Finance not found."
            )

        available_budget = (
            finance.monthly_income -
            finance.target_savings
        )

        allocated_budget = (
            MonthlyBudgetService.total_allocated_budget(
                budget.user_id,
                budget.year,
                budget.month
            )
        )

        allocated_budget -= budget.allocated_amount

        if allocated_budget + new_amount > available_budget:

            remaining = (
                available_budget -
                allocated_budget
            )

            return (
                False,
                f"You can allocate only ₹{remaining:.2f}."
            )

        return (
            True,
            "Budget update allowed."
        )

    @staticmethod
    def create_budget(user_id, form):
        """
        Create a monthly budget.
        """

        budget = MonthlyBudget(
            user_id=user_id,
            category_id=form.category.data,
            year=form.year.data,
            month=form.month.data,
            allocated_amount=form.allocated_amount.data
        )

        db.session.add(budget)
        db.session.commit()

        return budget

    @staticmethod
    def update_budget(budget, form):
        """
        Update an existing budget.
        """
        budget.allocated_amount = form.allocated_amount.data

        db.session.commit()

        return budget

    @staticmethod
    def delete_budget(budget):
        """
        Delete a budget.
        """

        db.session.delete(budget)
        db.session.commit()