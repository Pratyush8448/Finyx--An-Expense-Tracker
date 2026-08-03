from flask_wtf import FlaskForm
from wtforms import (
    DecimalField,
    DateField,
    StringField,
    TextAreaField,
    SubmitField,
)
from wtforms.validators import (
    DataRequired,
    NumberRange,
    Length,
)


class IncomeForm(FlaskForm):

    amount = DecimalField(
        "Amount",
        places=2,
        validators=[
            DataRequired(
                message="Amount is required."
            ),
            NumberRange(
                min=0.01,
                message="Amount must be greater than zero."
            ),
        ],
    )

    date = DateField(
        "Date",
        format="%Y-%m-%d",
        validators=[
            DataRequired(
                message="Date is required."
            )
        ],
    )

    source = StringField(
        "Source",
        validators=[
            DataRequired(
                message="Source is required."
            ),
            Length(max=100),
        ],
    )

    notes = TextAreaField(
        "Notes",
        validators=[
            Length(max=500)
        ],
    )

    submit = SubmitField("Add Income")