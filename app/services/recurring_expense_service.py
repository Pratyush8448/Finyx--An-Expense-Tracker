from app.extensions import db
from app.models import (
    RecurringExpense,
    MonthlyFinance
)


class RecurringExpenseService:
    """
    Handles recurring expense operations.
    """

    @staticmethod
    def get_current_month_finance(user_id):
        """
        Get latest monthly finance.
        """

        return (
            MonthlyFinance.query
            .filter_by(user_id=user_id)
            .order_by(
                MonthlyFinance.year.desc(),
                MonthlyFinance.month.desc()
            )
            .first()
        )

    @staticmethod
    def get_recurring_expenses(user_id):
        """
        Return all recurring expenses.
        """

        return (
            RecurringExpense.query
            .filter_by(user_id=user_id)
            .order_by(
                RecurringExpense.title
            )
            .all()
        )

    @staticmethod
    def get_recurring_expense(
        user_id,
        recurring_expense_id
    ):
        """
        Return a single recurring expense.
        """

        return (
            RecurringExpense.query
            .filter_by(
                id=recurring_expense_id,
                user_id=user_id
            )
            .first()
        )

    @staticmethod
    def create_recurring_expense(
        user_id,
        form
    ):
        """
        Create a recurring expense.
        """

        recurring_expense = RecurringExpense(

            user_id=user_id,

            category_id=form.category.data,

            title=form.title.data.strip(),

            amount=form.amount.data,

            frequency=form.frequency.data,

            start_date=form.start_date.data,

            end_date=form.end_date.data,

            notes=form.notes.data,

            is_active=form.is_active.data

        )

        db.session.add(
            recurring_expense
        )

        db.session.commit()

        return recurring_expense

    @staticmethod
    def update_recurring_expense(
        recurring_expense,
        form
    ):
        """
        Update recurring expense.
        """

        recurring_expense.category_id = form.category.data

        recurring_expense.title = form.title.data.strip()

        recurring_expense.amount = form.amount.data

        recurring_expense.frequency = form.frequency.data

        recurring_expense.start_date = form.start_date.data

        recurring_expense.end_date = form.end_date.data

        recurring_expense.notes = form.notes.data

        recurring_expense.is_active = form.is_active.data

        db.session.commit()

    @staticmethod
    def delete_recurring_expense(
        recurring_expense
    ):
        """
        Delete recurring expense.
        """

        db.session.delete(
            recurring_expense
        )

        db.session.commit()

    @staticmethod
    def toggle_status(
        recurring_expense
    ):
        """
        Activate / Deactivate recurring expense.
        """

        recurring_expense.is_active = (
            not recurring_expense.is_active
        )

        db.session.commit()