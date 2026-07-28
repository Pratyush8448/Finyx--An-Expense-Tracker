from flask_wtf import FlaskForm

from wtforms import (
    DecimalField,
    SelectField,
    SubmitField,
    IntegerField
)

from wtforms.validators import (
    DataRequired,
    NumberRange
)


class MonthlyBudgetForm(FlaskForm):

    year = IntegerField(
        "Year",
        validators=[
            DataRequired(),
            NumberRange(min=2024, max=2100)
        ]
    )

    month = SelectField(
        "Month",
        coerce=int,
        validators=[
            DataRequired()
        ],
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
        ]
    )

    category = SelectField(
        "Category",
        coerce=int,
        validators=[DataRequired()]
    )

    allocated_amount = DecimalField(
        "Allocated Budget",
        places=2,
        validators=[
            DataRequired(),
            NumberRange(min=0)
        ]
    )

    submit = SubmitField("Save Budget")