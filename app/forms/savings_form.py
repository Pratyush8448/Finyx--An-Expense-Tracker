from flask_wtf import FlaskForm

from wtforms import (
    StringField,
    DecimalField,
    SelectField,
    DateField,
    TextAreaField,
    SubmitField
)

from wtforms.validators import (
    DataRequired,
    Length,
    NumberRange,
    Optional
)


class SavingsForm(FlaskForm):
    """
    Form for creating and updating savings.
    """

    name = StringField(
        "Savings Name",
        validators=[
            DataRequired(),
            Length(max=100)
        ]
    )

    type = SelectField(
        "Savings Type",
        choices=[
            ("Savings Account", "Savings Account"),
            ("Emergency Fund", "Emergency Fund"),
            ("Vacation Fund", "Vacation Fund"),
            ("Education Fund", "Education Fund"),
            ("Gold", "Gold"),
            ("Cash", "Cash"),
            ("Other", "Other")
        ],
        validators=[
            DataRequired()
        ]
    )

    amount = DecimalField(
        "Amount Invested",
        places=2,
        validators=[
            DataRequired(),
            NumberRange(min=0.01)
        ]
    )

    current_value = DecimalField(
        "Current Value",
        places=2,
        validators=[
            DataRequired(),
            NumberRange(min=0.01)
        ]
    )

    purchase_date = DateField(
        "Purchase Date",
        validators=[
            DataRequired()
        ]
    )

    interest_rate = DecimalField(
        "Interest Rate (%)",
        places=2,
        validators=[
            Optional()
        ]
    )

    maturity_date = DateField(
        "Maturity Date",
        validators=[
            Optional()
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
        "Save Savings"
    )