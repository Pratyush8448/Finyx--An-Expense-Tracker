from app.extensions import db
from app.models import Category


class CategoryService:
    """
    Handles category operations.
    """

    @staticmethod
    def get_categories(user_id):
        return Category.query.filter_by(
            user_id=user_id
        ).order_by(Category.name).all()

    @staticmethod
    def category_exists(user_id, name):
        return Category.query.filter_by(
            user_id=user_id,
            name=name
        ).first()

    @staticmethod
    def create_category(user_id, form):

        category = Category(
            user_id=user_id,
            name=form.name.data,
            icon=form.icon.data,
            color=form.color.data
        )

        db.session.add(category)
        db.session.commit()

        return category

    @staticmethod
    def update_category(category, form):

        category.name = form.name.data
        category.icon = form.icon.data
        category.color = form.color.data

        db.session.commit()

    @staticmethod
    def delete_category(category):
        """
        Delete a category if it is allowed.
        """

        if category.is_default:
            return False, "Default categories cannot be deleted."

        if category.expenses:
            return False, "Category is being used by expenses."

        db.session.delete(category)
        db.session.commit()

        return True, "Category deleted successfully."


    @staticmethod
    def create_default_categories(user_id):
        """
        Create default categories for a new user.
        """

        default_categories = [

            ("Food", "bi-cup-hot", "#fd7e14"),
            ("Fuel", "bi-fuel-pump", "#dc3545"),
            ("Transport", "bi-bus-front", "#0d6efd"),
            ("Shopping", "bi-bag", "#6f42c1"),
            ("Rent", "bi-house-door", "#198754"),
            ("Bills", "bi-receipt", "#20c997"),
            ("Medical", "bi-heart-pulse", "#e83e8c"),
            ("Entertainment", "bi-controller", "#ffc107"),
            ("Education", "bi-book", "#6610f2"),
            ("Salary", "bi-cash-stack", "#198754"),
            ("Investment", "bi-graph-up-arrow", "#0dcaf0"),
            ("Other", "bi-three-dots", "#6c757d")

        ]

        for name, icon, color in default_categories:

            category = Category(
                user_id=user_id,
                name=name,
                icon=icon,
                color=color,
                is_default=True
            )

            db.session.add(category)

        db.session.commit()