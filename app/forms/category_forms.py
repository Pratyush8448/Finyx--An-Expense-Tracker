from flask_wtf import FlaskForm

from wtforms import (
    StringField,
    SubmitField
)

from wtforms.validators import (
    DataRequired,
    Length
)


class CategoryForm(FlaskForm):
    """
    Create/Edit Category.
    """

    name = StringField(
        "Category Name",
        validators=[
            DataRequired(),
            Length(min=2, max=50)
        ]
    )

    icon = StringField(
        "Bootstrap Icon",
        validators=[
            Length(max=50)
        ]
    )

    color = StringField(
        "Color",
        default="#0d6efd",
        validators=[
            DataRequired(),
            Length(max=20)
        ]
    )

    submit = SubmitField("Save Category")