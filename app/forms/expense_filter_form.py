from flask_wtf import FlaskForm

from wtforms import (
    StringField,
    SelectField,
    DateField,
    SubmitField
)

from wtforms.validators import Optional


class ExpenseFilterForm(FlaskForm):
    """
    Filter expenses displayed on the list page.
    """

    search = StringField(
        "Search",
        validators=[Optional()]
    )

    category = SelectField(
        "Category",
        coerce=int,
        validators=[Optional()]
    )

    payment_method = SelectField(
        "Payment Method",
        validators=[Optional()]
    )

    from_date = DateField(
        "From",
        validators=[Optional()]
    )

    to_date = DateField(
        "To",
        validators=[Optional()]
    )

    submit = SubmitField("Apply Filters")