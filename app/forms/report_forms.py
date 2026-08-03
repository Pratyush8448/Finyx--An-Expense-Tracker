from datetime import date

from flask_wtf import FlaskForm
from wtforms import (
    SelectField,
    DateField,
    SubmitField,
)
from wtforms.validators import DataRequired


class ReportForm(FlaskForm):

    current_year = date.today().year

    month = SelectField(

        "Month",

        choices=[

            ("1", "January"),
            ("2", "February"),
            ("3", "March"),
            ("4", "April"),
            ("5", "May"),
            ("6", "June"),
            ("7", "July"),
            ("8", "August"),
            ("9", "September"),
            ("10", "October"),
            ("11", "November"),
            ("12", "December"),

        ],

        default=str(date.today().month),

        validators=[DataRequired()]

    )

    start_date = DateField(

        "Start Date",

        format="%Y-%m-%d",

        validators=[DataRequired()]

    )

    end_date = DateField(

        "End Date",

        format="%Y-%m-%d",

        validators=[DataRequired()]

    )

    submit = SubmitField("Generate Report")