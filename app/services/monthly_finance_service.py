from datetime import datetime

from app.extensions import db
from app.models import MonthlyFinance


class MonthlyFinanceService:
    """
    Handles all Monthly Finance business logic.
    """

    @staticmethod
    def month_exists(user_id, year, month):
        """
        Check whether a finance record already exists.
        """
        return MonthlyFinance.query.filter_by(
            user_id=user_id,
            year=year,
            month=month
        ).first()

    @staticmethod
    def create_month(user_id, form):
        """
        Create a monthly finance record.
        """

        finance = MonthlyFinance(
            user_id=user_id,
            year=form.year.data,
            month=form.month.data,
            monthly_income=form.monthly_income.data,
            pocket_money=form.pocket_money.data or 0,
            target_savings=form.target_savings.data or 0,
            currency=form.currency.data
        )

        db.session.add(finance)
        db.session.commit()

        return finance

    @staticmethod
    def update_month(finance, form):
        """
        Update an existing monthly finance record.
        """

        finance.monthly_income = form.monthly_income.data
        finance.pocket_money = form.pocket_money.data or 0
        finance.target_savings = form.target_savings.data or 0
        finance.currency = form.currency.data

        db.session.commit()

        return finance

    @staticmethod
    def get_month(user_id, year, month):
        """
        Return finance for a specific month.
        """

        return MonthlyFinance.query.filter_by(
            user_id=user_id,
            year=year,
            month=month
        ).first()

    @staticmethod
    def get_current_month(user_id):
        """
        Return current month's finance.
        """

        today = datetime.now()

        return MonthlyFinance.query.filter_by(
            user_id=user_id,
            year=today.year,
            month=today.month
        ).first()

    @staticmethod
    def calculate_available_budget(finance):
        """
        Calculate available budget.
        """

        return (
            finance.monthly_income -
            finance.target_savings
        )