from app.extensions import db

from app.models import (
    Deposit,
    DepositType
)


class DepositService:
    """
    Handles deposit operations.
    """

    @staticmethod
    def get_deposits(user_id):
        """
        Return all deposits.
        """

        return (
            Deposit.query
            .filter_by(user_id=user_id)
            .order_by(
                Deposit.start_date.desc()
            )
            .all()
        )

    @staticmethod
    def get_deposit(
        user_id,
        deposit_id
    ):
        """
        Return a single deposit.
        """

        return (
            Deposit.query
            .filter_by(
                id=deposit_id,
                user_id=user_id
            )
            .first()
        )

    @staticmethod
    def create_deposit(
        user_id,
        form
    ):
        """
        Create a new deposit.
        """

        deposit = Deposit(

            user_id=user_id,

            deposit_type=DepositType[
                form.deposit_type.data
            ],

            bank_name=form.bank_name.data.strip(),

            deposit_name=form.deposit_name.data.strip(),

            principal_amount=form.principal_amount.data,

            monthly_deposit=form.monthly_deposit.data,

            interest_rate=form.interest_rate.data,

            tenure_months=form.tenure_months.data,

            start_date=form.start_date.data,

            maturity_date=form.maturity_date.data,

            maturity_amount=form.maturity_amount.data,

            current_value=form.current_value.data,

            penalty=form.penalty.data,

            notes=form.notes.data

        )

        db.session.add(deposit)

        db.session.commit()

        return deposit

    @staticmethod
    def update_deposit(
        deposit,
        form
    ):
        """
        Update an existing deposit.
        """

        deposit.deposit_type = DepositType[
            form.deposit_type.data
        ]

        deposit.bank_name = form.bank_name.data.strip()

        deposit.deposit_name = form.deposit_name.data.strip()

        deposit.principal_amount = form.principal_amount.data

        deposit.monthly_deposit = form.monthly_deposit.data

        deposit.interest_rate = form.interest_rate.data

        deposit.tenure_months = form.tenure_months.data

        deposit.start_date = form.start_date.data

        deposit.maturity_date = form.maturity_date.data

        deposit.maturity_amount = form.maturity_amount.data

        deposit.current_value = form.current_value.data

        deposit.penalty = form.penalty.data

        deposit.notes = form.notes.data

        db.session.commit()

    @staticmethod
    def delete_deposit(
        deposit
    ):
        """
        Delete a deposit.
        """

        db.session.delete(deposit)

        db.session.commit()

    @staticmethod
    def total_principal(user_id):
        """
        Total principal invested.
        """

        deposits = DepositService.get_deposits(
            user_id
        )

        return sum(
            deposit.principal_amount
            for deposit in deposits
        )

    @staticmethod
    def total_current_value(user_id):
        """
        Total current value.
        """

        deposits = DepositService.get_deposits(
            user_id
        )

        return sum(
            deposit.current_value or 0
            for deposit in deposits
        )

    @staticmethod
    def total_maturity_value(user_id):
        """
        Total maturity value.
        """

        deposits = DepositService.get_deposits(
            user_id
        )

        return sum(
            deposit.maturity_amount or 0
            for deposit in deposits
        )

    @staticmethod
    def total_rd_monthly(user_id):
        """
        Total monthly RD contribution.
        """

        deposits = DepositService.get_deposits(
            user_id
        )

        return sum(
            deposit.monthly_deposit or 0
            for deposit in deposits
            if deposit.deposit_type == DepositType.RD
        )