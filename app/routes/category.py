from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    url_for
)

from flask_login import (
    current_user,
    login_required
)

from app.extensions import db
from app.forms.category_forms import CategoryForm
from app.models import Category
from app.services.category_service import CategoryService


category_bp = Blueprint(
    "category",
    __name__
)


@category_bp.route("/")
@login_required
def list_categories():

    categories = CategoryService.get_categories(
        current_user.id
    )

    return render_template(
        "category/list.html",
        categories=categories
    )


@category_bp.route("/add", methods=["GET", "POST"])
@login_required
def add_category():

    form = CategoryForm()

    if form.validate_on_submit():

        existing = CategoryService.category_exists(
            current_user.id,
            form.name.data
        )

        if existing:

            flash(
                "Category already exists.",
                "warning"
            )

            return redirect(
                url_for("category.add_category")
            )

        CategoryService.create_category(
            current_user.id,
            form
        )

        flash(
            "Category created successfully.",
            "success"
        )

        return redirect(
            url_for("category.list_categories")
        )

    return render_template(
        "category/add.html",
        form=form
    )


@category_bp.route(
    "/edit/<int:category_id>",
    methods=["GET", "POST"]
)
@login_required
def edit_category(category_id):

    category = Category.query.get_or_404(category_id)

    if category.user_id != current_user.id:

        flash(
            "Unauthorized access.",
            "danger"
        )

        return redirect(
            url_for("category.list_categories")
        )

    form = CategoryForm(obj=category)

    if form.validate_on_submit():

        CategoryService.update_category(
            category,
            form
        )

        flash(
            "Category updated successfully.",
            "success"
        )

        return redirect(
            url_for("category.list_categories")
        )

    return render_template(
        "category/edit.html",
        form=form
    )


@category_bp.route("/delete/<int:category_id>")
@login_required
def delete_category(category_id):

    category = Category.query.get_or_404(category_id)

    if category.user_id != current_user.id:

        flash(
            "Unauthorized access.",
            "danger"
        )

        return redirect(
            url_for("category.list_categories")
        )

    CategoryService.delete_category(category)

    flash(
        "Category deleted successfully.",
        "success"
    )

    return redirect(
        url_for("category.list_categories")
    )