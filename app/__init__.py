import os

from flask import Flask, render_template
from werkzeug.middleware.proxy_fix import ProxyFix
from app.config.config import config
from app.extensions import (
    csrf,
    db,
    limiter,
    login_manager,
    mail,
    migrate,
    talisman
)


def create_app(config_name=None):
    """
    Application Factory
    """

    app = Flask(__name__, instance_relative_config=True)

    app.wsgi_app = ProxyFix(
        app.wsgi_app,
        x_proto=1,
        x_host=1
    )
    # ---------------------------------------------------------
    # Load Configuration
    # ---------------------------------------------------------

    if config_name is None:
        config_name = os.getenv("FLASK_ENV", "development")

    app.config.from_object(
        config.get(config_name, config["default"])
    )

    # ---------------------------------------------------------
    # Initialize Extensions
    # ---------------------------------------------------------

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)
    mail.init_app(app)
    limiter.init_app(app)
    talisman.init_app(
        app,
        content_security_policy=None
    )
    # ---------------------------------------------------------
    # Import Database Models
    # ---------------------------------------------------------

    from app import models


    @login_manager.user_loader
    def load_user(user_id):
        """
        Load user from database.
        """
        return models.User.query.get(int(user_id))

    # ---------------------------------------------------------
    # Register Blueprints
    # ---------------------------------------------------------

    from app.routes.auth import auth_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.expense import expense_bp
    from app.routes.profile import profile_bp
    from app.routes.savings import savings_bp
    from app.routes.investment import investment_bp
    from app.routes.goals import goals_bp
    from app.routes.settings import settings_bp
    from app.routes.monthly_finance import monthly_finance_bp
    from app.routes.category import category_bp
    from app.routes.monthly_budget import monthly_budget_bp
    from app.routes.recurring_expense import recurring_expense_bp
    from app.routes.deposit import deposit_bp
    from app.routes.home import home_bp
    from app.routes.income import income_bp
    from app.routes.report import report_bp


    app.register_blueprint(home_bp)
    app.register_blueprint(auth_bp)

    app.register_blueprint(
        dashboard_bp,
        url_prefix="/dashboard"
    )

    app.register_blueprint(
        income_bp,
        url_prefix="/income"
    )

    app.register_blueprint(
        monthly_finance_bp,
        url_prefix="/monthly-finance"
    )

    app.register_blueprint(
    category_bp,
    url_prefix="/categories"
    )

    app.register_blueprint(
        report_bp,
        url_prefix="/reports"
    )

    app.register_blueprint(
    deposit_bp,
    url_prefix="/deposits"
)

    app.register_blueprint(
    recurring_expense_bp,
    url_prefix="/recurring-expenses"
    )

    app.register_blueprint(
    monthly_budget_bp,
    url_prefix="/monthly-budget"
    )   

    app.register_blueprint(
        expense_bp,
        url_prefix="/expenses"
    )

    app.register_blueprint(
        profile_bp,
        url_prefix="/profile"
    )

    app.register_blueprint(
        savings_bp,
        url_prefix="/savings"
    )

    app.register_blueprint(
        investment_bp,
        url_prefix="/investments"
    )

    app.register_blueprint(
        goals_bp,
        url_prefix="/goals"
    )

    app.register_blueprint(
        settings_bp,
        url_prefix="/settings"
    )

    # ---------------------------------------------------------
    # Error Handlers
    # ---------------------------------------------------------

    @app.errorhandler(404)
    def page_not_found(error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def internal_server_error(error):
        db.session.rollback()
        return render_template("errors/500.html"), 500

    return app