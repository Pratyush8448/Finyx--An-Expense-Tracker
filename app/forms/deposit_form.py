from flask_wtf import FlaskForm

from wtforms import (
    StringField,
    SelectField,
    DecimalField,
    IntegerField,
    DateField,
    TextAreaField,
    SubmitField
)

from wtforms.validators import (
    DataRequired,
    NumberRange,
    Length,
    Optional
)


class DepositForm(FlaskForm):
    """
    Form for creating and updating deposits.
    """

    deposit_type = SelectField(
        "Deposit Type",
        choices=[
            ("FD", "Fixed Deposit"),
            ("RD", "Recurring Deposit")
        ],
        validators=[DataRequired()]
    )

    bank_name = StringField(
        "Bank Name",
        validators=[
            DataRequired(),
            Length(max=100)
        ]
    )

    deposit_name = StringField(
        "Deposit Name",
        validators=[
            DataRequired(),
            Length(max=100)
        ]
    )

    principal_amount = DecimalField(
        "Principal Amount",
        places=2,
        validators=[
            DataRequired(),
            NumberRange(min=0)
        ]
    )

    monthly_deposit = DecimalField(
        "Monthly Deposit (RD Only)",
        places=2,
        validators=[
            Optional(),
            NumberRange(min=0)
        ]
    )

    interest_rate = DecimalField(
        "Interest Rate (%)",
        places=2,
        validators=[
            DataRequired(),
            NumberRange(min=0)
        ]
    )

    tenure_months = IntegerField(
        "Tenure (Months)",
        validators=[
            DataRequired(),
            NumberRange(min=1)
        ]
    )

    start_date = DateField(
        "Start Date",
        validators=[DataRequired()]
    )

    maturity_date = DateField(
        "Maturity Date",
        validators=[DataRequired()]
    )

    maturity_amount = DecimalField(
        "Expected Maturity Amount",
        places=2,
        validators=[
            Optional(),
            NumberRange(min=0)
        ]
    )

    current_value = DecimalField(
        "Current Value",
        places=2,
        validators=[
            Optional(),
            NumberRange(min=0)
        ]
    )

    penalty = DecimalField(
        "Premature Withdrawal Penalty",
        places=2,
        validators=[
            Optional(),
            NumberRange(min=0)
        ]
    )

    notes = TextAreaField(
        "Notes",
        validators=[
            Optional(),
            Length(max=500)
        ]
    )

    submit = SubmitField(
        "Save Deposit"
    )