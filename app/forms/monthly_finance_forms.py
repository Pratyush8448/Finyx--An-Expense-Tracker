from flask_wtf import FlaskForm
from wtforms import (
    DecimalField,
    IntegerField,
    SelectField,
    SubmitField
)
from wtforms.validators import (
    DataRequired,
    NumberRange
)


class MonthlyFinanceForm(FlaskForm):
    """
    Monthly finance setup form.
    """

    year = IntegerField(
        "Year",
        validators=[
            DataRequired(),
            NumberRange(min=2025, max=2100)
        ]
    )

    month = SelectField(
        "Month",
        choices=[
            (1, "January"),
            (2, "February"),
            (3, "March"),
            (4, "April"),
            (5, "May"),
            (6, "June"),
            (7, "July"),
            (8, "August"),
            (9, "September"),
            (10, "October"),
            (11, "November"),
            (12, "December"),
        ],
        coerce=int,
        validators=[DataRequired()]
    )

    monthly_income = DecimalField(
        "Monthly Income",
        places=2,
        validators=[
            DataRequired(),
            NumberRange(min=0)
        ]
    )

    pocket_money = DecimalField(
        "Pocket Money",
        places=2,
        default=0,
        validators=[
            NumberRange(min=0)
        ]
    )

    target_savings = DecimalField(
        "Target Savings",
        places=2,
        default=0,
        validators=[
            NumberRange(min=0)
        ]
    )

    currency = SelectField(
        "Currency",
        choices=[
            ("INR", "Indian Rupee (₹)"),
            ("USD", "US Dollar ($)"),
            ("EUR", "Euro (€)"),
            ("GBP", "British Pound (£)")
        ],
        default="INR"
    )

    submit = SubmitField("Save")