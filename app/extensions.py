from flask_login import LoginManager
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_mail import Mail
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from flask_talisman import Talisman
from flask_wtf.csrf import CSRFProtect

# -----------------------------------------------------------------------------
# SQLAlchemy Database
# -----------------------------------------------------------------------------

db = SQLAlchemy()

# -----------------------------------------------------------------------------
# Database Migration
# -----------------------------------------------------------------------------

migrate = Migrate()

# -----------------------------------------------------------------------------
# User Authentication
# -----------------------------------------------------------------------------

login_manager = LoginManager()


login_manager.login_view = "auth.login"

login_manager.login_message = (
    "Please login to continue."
)

login_manager.login_message_category = "warning"

login_manager.session_protection = "strong"

# -----------------------------------------------------------------------------
# CSRF Protection
# -----------------------------------------------------------------------------

csrf = CSRFProtect()

# -----------------------------------------------------------------------------
# Email Support
# -----------------------------------------------------------------------------

mail = Mail()

# -----------------------------------------------------------------------------
# Rate Limiting
# -----------------------------------------------------------------------------

limiter = Limiter(
    key_func=get_remote_address,
    default_limits=[]
)

# -----------------------------------------------------------------------------
# Security Headers
# -----------------------------------------------------------------------------

# Security policies will be configured inside create_app().
talisman = Talisman()