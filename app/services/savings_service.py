from app.extensions import db
from app.models import Savings


class SavingsService:
    """
    Handles savings operations.
    """

    @staticmethod
    def get_savings(user_id):
        """
        Return all savings.
        """

        return (
            Savings.query
            .filter_by(user_id=user_id)
            .order_by(Savings.name)
            .all()
        )

    @staticmethod
    def get_saving(
        user_id,
        saving_id
    ):
        """
        Return a single saving.
        """

        return (
            Savings.query
            .filter_by(
                id=saving_id,
                user_id=user_id
            )
            .first()
        )

    @staticmethod
    def create_saving(
        user_id,
        form
    ):
        """
        Create a saving.
        """

        saving = Savings(

            user_id=user_id,

            name=form.name.data.strip(),

            type=form.type.data,

            amount=form.amount.data,

            current_value=form.current_value.data,

            purchase_date=form.purchase_date.data,

            interest_rate=form.interest_rate.data,

            maturity_date=form.maturity_date.data,

            notes=form.notes.data

        )

        db.session.add(
            saving
        )

        db.session.commit()

        return saving

    @staticmethod
    def update_saving(
        saving,
        form
    ):
        """
        Update saving.
        """

        saving.name = form.name.data.strip()

        saving.type = form.type.data

        saving.amount = form.amount.data

        saving.current_value = form.current_value.data

        saving.purchase_date = form.purchase_date.data

        saving.interest_rate = form.interest_rate.data

        saving.maturity_date = form.maturity_date.data

        saving.notes = form.notes.data

        db.session.commit()

    @staticmethod
    def delete_saving(
        saving
    ):
        """
        Delete saving.
        """

        db.session.delete(
            saving
        )

        db.session.commit()

    @staticmethod
    def total_savings(
        user_id
    ):
        """
        Total current value of all savings.
        """

        savings = SavingsService.get_savings(
            user_id
        )

        return sum(

            saving.current_value

            for saving in savings

        )

    @staticmethod
    def total_invested(
        user_id
    ):
        """
        Total invested amount.
        """

        savings = SavingsService.get_savings(
            user_id
        )

        return sum(

            saving.amount

            for saving in savings

        )

    @staticmethod
    def total_profit(
        user_id
    ):
        """
        Total profit/loss.
        """

        return (

            SavingsService.total_savings(user_id)

            -

            SavingsService.total_invested(user_id)

        )