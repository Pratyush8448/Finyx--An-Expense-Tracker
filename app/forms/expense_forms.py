from flask_wtf import FlaskForm

from wtforms import (
    DecimalField,
    DateField,
    SelectField,
    StringField,
    TextAreaField,
    SubmitField
)

from wtforms.validators import (
    DataRequired,
    NumberRange,
    Optional,
    Length
)

from app.models import PaymentMethod


class ExpenseForm(FlaskForm):
    """
    Expense Entry Form.
    """

    category = SelectField(
        "Category",
        coerce=int,
        validators=[DataRequired()]
    )

    amount = DecimalField(
        "Amount",
        places=2,
        validators=[
            DataRequired(),
            NumberRange(min=0.01)
        ]
    )

    expense_date = DateField(
        "Expense Date",
        validators=[DataRequired()]
    )

    merchant = StringField(
        "Merchant",
        validators=[
            Optional(),
            Length(max=150)
        ]
    )

    payment_method = SelectField(
        "Payment Method",
        choices=[
            (method.name, method.value)
            for method in PaymentMethod
        ],
        validators=[DataRequired()]
    )

    notes = TextAreaField(
        "Notes",
        validators=[
            Optional(),
            Length(max=500)
        ]
    )

    submit = SubmitField("Save Expense")