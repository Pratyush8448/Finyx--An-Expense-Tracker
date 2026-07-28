from flask_wtf import FlaskForm

from wtforms import (
    StringField,
    SelectField,
    DecimalField,
    DateField,
    TextAreaField,
    BooleanField,
    SubmitField
)

from wtforms.validators import (
    DataRequired,
    Length,
    NumberRange,
    Optional
)


class RecurringExpenseForm(FlaskForm):
    """
    Form for creating and updating recurring expenses.
    """

    title = StringField(
        "Title",
        validators=[
            DataRequired(),
            Length(max=100)
        ]
    )

    category = SelectField(
        "Category",
        coerce=int,
        validators=[
            DataRequired()
        ]
    )

    amount = DecimalField(
        "Amount",
        places=2,
        validators=[
            DataRequired(),
            NumberRange(min=0.01)
        ]
    )

    frequency = SelectField(
        "Frequency",
        choices=[
            ("DAILY", "Daily"),
            ("WEEKLY", "Weekly"),
            ("MONTHLY", "Monthly"),
            ("YEARLY", "Yearly")
        ],
        validators=[
            DataRequired()
        ]
    )

    start_date = DateField(
        "Start Date",
        validators=[
            DataRequired()
        ]
    )

    end_date = DateField(
        "End Date",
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

    is_active = BooleanField(
        "Active",
        default=True
    )

    submit = SubmitField(
        "Save Recurring Expense"
    )