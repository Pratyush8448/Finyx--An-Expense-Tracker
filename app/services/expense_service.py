from app.extensions import db
from app.models import Expense, MonthlyFinance, PaymentMethod
from sqlalchemy import and_


class ExpenseService:
    """
    Handles expense operations.
    """

    @staticmethod
    def get_expenses(user_id, year, month):
        """
        Return all expenses for a month.
        """

        return Expense.query.filter(
            Expense.user_id == user_id,
            db.extract("year", Expense.expense_date) == year,
            db.extract("month", Expense.expense_date) == month
        ).order_by(
            Expense.expense_date.desc()
        ).all()
        
        

    @staticmethod
    def create_expense(user_id, form):

        expense = Expense(
            user_id=user_id,
            category_id=form.category.data,
            amount=form.amount.data,
            expense_date=form.expense_date.data,
            merchant=form.merchant.data,
            payment_method=form.payment_method.data,
            notes=form.notes.data
        )

        db.session.add(expense)
        db.session.commit()


        return expense

    @staticmethod
    def update_expense(expense, form):

        expense.category_id = form.category.data
        expense.amount = form.amount.data
        expense.expense_date = form.expense_date.data
        expense.merchant = form.merchant.data
        expense.payment_method = form.payment_method.data
        expense.notes = form.notes.data

        db.session.commit()

        return expense

    @staticmethod
    def delete_expense(expense):

        db.session.delete(expense)
        db.session.commit()

    @staticmethod
    def get_total_monthly_expense(user_id, year, month):
        """
        Total expense of the month.
        """

        expenses = ExpenseService.get_expenses(
            user_id,
            year,
            month
        )

        return sum(
            expense.amount
            for expense in expenses
        )

    @staticmethod
    def get_current_month_finance(user_id):
        """
        Return current month's finance.
        """

        return MonthlyFinance.query.order_by(
            MonthlyFinance.year.desc(),
            MonthlyFinance.month.desc()
        ).filter_by(
            user_id=user_id
        ).first()


    @staticmethod
    def filter_expenses(user_id, form):
        """
        Filter expenses based on user-selected filters.
        """

        query = Expense.query.filter_by(
            user_id=user_id
        )

        if form.search.data:

            search = f"%{form.search.data.strip()}%"

            query = query.filter(
                (Expense.merchant.ilike(search)) |
                (Expense.notes.ilike(search))
            )

        if form.category.data != 0:

            query = query.filter(
                Expense.category_id == form.category.data
            )

        if form.payment_method.data:

            query = query.filter(
                Expense.payment_method ==
                PaymentMethod[form.payment_method.data]
            )

        if form.from_date.data:

            query = query.filter(
                Expense.expense_date >= form.from_date.data
            )

        if form.to_date.data:

            query = query.filter(
                Expense.expense_date <= form.to_date.data
            )

        return query.order_by(
            Expense.expense_date.desc(),
            Expense.created_at.desc()
        ).all()