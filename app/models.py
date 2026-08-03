from datetime import UTC, datetime, timedelta
from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from app.extensions import db
from sqlalchemy import Numeric
from enum import Enum


# ==========================================================
# Base Model
# ==========================================================

class BaseModel(db.Model):
    """
    Abstract base model.
    """

    __abstract__ = True

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(UTC)
    )

    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC)
    )


# ==========================================================
# User Model
# ==========================================================

class User(UserMixin, BaseModel):
    """
    Stores authentication information.
    """

    __tablename__ = "users"

    username = db.Column(
        db.String(50),
        unique=True,
        nullable=False,
        index=True
    )

    email = db.Column(
        db.String(120),
        unique=True,
        nullable=False,
        index=True
    )

    password_hash = db.Column(
        db.String(255),
        nullable=False
    )

    is_active = db.Column(
        db.Boolean,
        default=True,
        nullable=False
    )

    is_verified = db.Column(
        db.Boolean,
        default=False,
        nullable=False
    )

    last_login = db.Column(
        db.DateTime,
        nullable=True
    )

    failed_login_attempts = db.Column(
        db.Integer,
        default=0,
        nullable=False
    )

    locked_until = db.Column(
        db.DateTime,
        nullable=True
    )

    reset_token = db.Column(
    db.String(255),
    nullable=True,
    unique=True
    )

    reset_token_expires = db.Column(
        db.DateTime,
        nullable=True
    )

    email_verification_token = db.Column(
        db.String(255),
        nullable=True,
        unique=True
    )

    email_verified_at = db.Column(
        db.DateTime,
        nullable=True
    )

    # ------------------------------------------------------
    # Relationships
    # ------------------------------------------------------

    profile = db.relationship(
        "Profile",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan"
    )

    categories = db.relationship(
        "Category",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    budgets = db.relationship(
        "MonthlyBudget",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    expenses = db.relationship(
        "Expense",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    savings = db.relationship(
        "Savings",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    investments = db.relationship(
        "Investment",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    deposits = db.relationship(
    "Deposit",
    back_populates="user",
    cascade="all, delete-orphan"
    )

    goals = db.relationship(
        "Goal",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    income = db.relationship(
        "Income",
        back_populates="user",
        lazy=True,
        cascade="all, delete-orphan"
    )

    notifications = db.relationship(
        "Notification",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    activity_logs = db.relationship(
        "ActivityLog",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    settings = db.relationship(
        "Setting",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan"
    )

    monthly_closures = db.relationship(
        "MonthlyClosure",
        backref="user",
        lazy=True,
        cascade="all, delete-orphan"
    )




    monthly_finances = db.relationship(
    "MonthlyFinance",
    back_populates="user",
    cascade="all, delete-orphan"
    )

    # ------------------------------------------------------
    # Helper Methods
    # ------------------------------------------------------

    def set_password(self, password: str) -> None:
        """
        Hash and store the user's password.
        """
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        """
        Verify the user's password.
        """
        return check_password_hash(self.password_hash, password)

    @property
    def is_account_locked(self) -> bool:
        """
        Check whether the user's account is currently locked.
        """

        if self.locked_until is None:
            return False

        return datetime.now(UTC) < self.locked_until


    def increment_login_attempts(self) -> None:
        """
        Increment failed login attempts and lock account after
        five consecutive failures.
        """

        self.failed_login_attempts += 1

        if self.failed_login_attempts >= 5:
            self.locked_until = (
                datetime.now(UTC) +
                timedelta(minutes=15)
            )


    def reset_login_attempts(self) -> None:
        """
        Reset failed login attempts after successful login.
        """

        self.failed_login_attempts = 0
        self.locked_until = None

    def __repr__(self) -> str:
        return f"<User {self.username}>"


    # ==========================================================
# Profile Model
# ==========================================================

class Profile(BaseModel):
    """
    Stores user's personal profile information.
    """

    __tablename__ = "profiles"

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False,
        unique=True
    )

    full_name = db.Column(db.String(100), nullable=True)

    phone = db.Column(
        db.String(20),
        unique=True,
        nullable=True
    )

    date_of_birth = db.Column(
        db.Date,
        nullable=True
    )

    occupation = db.Column(
        db.String(100),
        nullable=True
    )

    profile_picture = db.Column(
    db.String(255),
    nullable=False,
    default="default.png"
)

    emergency_contact = db.Column(
        db.String(15),
        nullable=True
    )


    user = db.relationship(
        "User",
        back_populates="profile"
    )

    def __repr__(self):
        return f"<Profile {self.full_name}>"





# ==========================================================
# Monthly Finance Model
# ==========================================================

class MonthlyFinance(BaseModel):
    """
    Stores monthly financial information for a user.
    """

    __tablename__ = "monthly_finances"

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    year = db.Column(
        db.Integer,
        nullable=False
    )

    month = db.Column(
        db.Integer,
        nullable=False
    )

    monthly_income = db.Column(
        Numeric(12, 2),
        default=0,
        nullable=False
    )

    pocket_money = db.Column(
        Numeric(12, 2),
        default=0,
        nullable=False
    )

    target_savings = db.Column(
        Numeric(12, 2),
        default=0,
        nullable=False
    )

    currency = db.Column(
        db.String(10),
        default="INR",
        nullable=False
    )

    budget_locked = db.Column(
        db.Boolean,
        default=False,
        nullable=False
    )

    user = db.relationship(
        "User",
        back_populates="monthly_finances"
    )

    @property
    def available_budget(self):
        """
        Calculate the available budget for the month.
        """
        return (
            self.monthly_income -
            self.target_savings
        )


    __table_args__ = (
        db.UniqueConstraint(
            "user_id",
            "year",
            "month",
            name="unique_monthly_finance"
        ),
    )

    def __repr__(self):
        return (
            f"<MonthlyFinance "
            f"{self.month}/{self.year}>"
        )



class Income(BaseModel):
    __tablename__ = "income"

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    category_id = db.Column(
        db.Integer,
        db.ForeignKey("categories.id"),
        nullable=True
    )

    amount = db.Column(
        db.Numeric(10, 2),
        nullable=False
    )

    date = db.Column(
        db.Date,
        nullable=False,
        index=True
    )

    source = db.Column(
        db.String(100),
        nullable=False
    )

    notes = db.Column(
        db.Text
    )

    user = db.relationship(
        "User",
        back_populates="income"
    )

    category = db.relationship(
        "Category",
        back_populates="income"
    )


class MonthlyClosure(BaseModel):
    __tablename__ = "monthly_closures"

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    year = db.Column(db.Integer, nullable=False)
    month = db.Column(db.Integer, nullable=False)

    total_budget = db.Column(db.Float, nullable=False)
    total_expense = db.Column(db.Float, nullable=False)
    unused_budget = db.Column(db.Float, nullable=False)

    savings_added = db.Column(db.Float, nullable=False)

    closed_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    __table_args__ = (
        db.UniqueConstraint(
            "user_id",
            "year",
            "month",
            name="uq_month_closure"
        ),
    )




    

# ==========================================================
# Category Model
# ==========================================================

class Category(BaseModel):
    """
    Expense categories.
    """

    __tablename__ = "categories"

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    name = db.Column(
        db.String(50),
        nullable=False
    )

    icon = db.Column(
        db.String(50),
        nullable=True
    )

    color = db.Column(
        db.String(20),
        default="#0d6efd"
    )

    is_default = db.Column(
        db.Boolean,
        default=False
    )

    is_daily_tracking = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )
    

    user = db.relationship(
        "User",
        back_populates="categories"
    )

    budgets = db.relationship(
        "MonthlyBudget",
        back_populates="category",
        cascade="all, delete-orphan"
    )

    expenses = db.relationship(
        "Expense",
        back_populates="category",
        cascade="all, delete-orphan"
    )

    income = db.relationship(
        "Income",
        back_populates="category",
        cascade="all, delete-orphan"
    )

    __table_args__ = (
        db.UniqueConstraint(
            "user_id",
            "name",
            name="unique_category_per_user"
        ),
    )

    def __repr__(self):
        return f"<Category {self.name}>"




# ==========================================================
# Monthly Budget Model
# ==========================================================

class MonthlyBudget(BaseModel):
    """
    Monthly budget allocated to each category.
    """

    __tablename__ = "monthly_budgets"

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    category_id = db.Column(
        db.Integer,
        db.ForeignKey("categories.id"),
        nullable=False
    )

    year = db.Column(
        db.Integer,
        nullable=False
    )

    month = db.Column(
        db.SmallInteger,
        nullable=False
    )

    allocated_amount = db.Column(
    Numeric(12, 2),
    nullable=False
)

    user = db.relationship(
        "User",
        back_populates="budgets"
    )

    category = db.relationship(
        "Category",
        back_populates="budgets"
    )

    __table_args__ = (
        db.UniqueConstraint(
            "user_id",
            "category_id",
            "year",
            "month",
            name="unique_monthly_budget"
        ),
    )

    def __repr__(self):
        return (
            f"<Budget {self.category_id} "
            f"{self.month}/{self.year}>"
        )



from enum import Enum

class PaymentMethod(Enum):
    CASH = "Cash"
    UPI = "UPI"
    CARD = "Card"
    NET_BANKING = "Net Banking"
    WALLET = "Wallet"



# ==========================================================
# Expense Model
# ==========================================================

class Expense(BaseModel):
    """
    Stores individual expense records.
    """

    __tablename__ = "expenses"

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    category_id = db.Column(
        db.Integer,
        db.ForeignKey("categories.id"),
        nullable=False,
        index=True
    )

    amount = db.Column(
    Numeric(12, 2),
    nullable=False
)

    expense_date = db.Column(
        db.Date,
        nullable=False,
        index=True
    )

    merchant = db.Column(
        db.String(150),
        nullable=True
    )

    payment_method = db.Column(
    db.Enum(PaymentMethod),
    nullable=False
    )

    notes = db.Column(
        db.Text,
        nullable=True
    )

    receipt = db.Column(
        db.String(255),
        nullable=True
    )

    location = db.Column(
        db.String(255),
        nullable=True
    )

    user = db.relationship(
        "User",
        back_populates="expenses"
    )

    category = db.relationship(
        "Category",
        back_populates="expenses"
    )

    def __repr__(self):
        return (
            f"<Expense ₹{self.amount} - "
            f"{self.expense_date}>"
        )




# ==========================================================
# Savings Model
# ==========================================================

class Savings(BaseModel):
    """
    Stores savings and assets.
    """

    __tablename__ = "savings"

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    name = db.Column(db.String(100), nullable=False)

    type = db.Column(db.String(50), nullable=False)

    amount = db.Column(
    Numeric(12, 2),
    nullable=False
)

    current_value = db.Column(
    Numeric(12, 2),
    nullable=False
)

    purchase_date = db.Column(db.Date)

    interest_rate = db.Column(db.Float)

    maturity_date = db.Column(db.Date)

    notes = db.Column(db.Text)

    user = db.relationship(
        "User",
        back_populates="savings"
    )


    transactions = db.relationship(
        "SavingsTransaction",
        back_populates="savings",
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Savings {self.name}>"



# ==========================================================
# Investment Model
# ==========================================================

class Investment(BaseModel):
    """
    Stores investment details.
    """

    __tablename__ = "investments"

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    name = db.Column(db.String(100), nullable=False)

    investment_type = db.Column(db.String(50), nullable=False)

    invested_amount = db.Column(
    Numeric(12, 2),
    nullable=False
)
    current_value = db.Column(
    Numeric(12, 2),
    nullable=False
)

    purchase_date = db.Column(db.Date)

    notes = db.Column(db.Text)

    user = db.relationship(
        "User",
        back_populates="investments"
    )

    def __repr__(self):
        return f"<Investment {self.name}>"


class DepositType(Enum):
    """
    Type of bank deposit.
    """

    FD = "Fixed Deposit"
    RD = "Recurring Deposit"

# ==========================================================
# Fixed Deposit Model
# ==========================================================

class Deposit(BaseModel):
    """
    Stores both Fixed Deposits (FD) and
    Recurring Deposits (RD).
    """

    __tablename__ = "deposits"

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    deposit_type = db.Column(
        db.Enum(DepositType),
        nullable=False
    )

    bank_name = db.Column(
        db.String(100),
        nullable=False
    )

    deposit_name = db.Column(
        db.String(100),
        nullable=False
    )

    principal_amount = db.Column(
        Numeric(12, 2),
        nullable=False
    )

    monthly_deposit = db.Column(
        Numeric(12, 2),
        nullable=True
    )

    interest_rate = db.Column(
        Numeric(5, 2),
        nullable=False
    )

    tenure_months = db.Column(
        db.Integer,
        nullable=False
    )

    start_date = db.Column(
        db.Date,
        nullable=False
    )

    maturity_date = db.Column(
        db.Date,
        nullable=False
    )

    maturity_amount = db.Column(
        Numeric(12, 2),
        nullable=True
    )

    current_value = db.Column(
        Numeric(12, 2),
        nullable=True
    )

    penalty = db.Column(
        Numeric(12, 2),
        nullable=True
    )

    notes = db.Column(
        db.Text,
        nullable=True
    )

    user = db.relationship(
        "User",
        back_populates="deposits"
    )

    def __repr__(self):
        return (
            f"<Deposit {self.deposit_name}>"
        )




# ==========================================================
# Goal Model
# ==========================================================

class Goal(BaseModel):
    """
    Stores financial goals.
    """

    __tablename__ = "goals"

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    title = db.Column(db.String(100), nullable=False)

    target_amount = db.Column(
    Numeric(12, 2),
    nullable=False
)

    saved_amount = db.Column(
    Numeric(12, 2),
    nullable=False
)
    target_date = db.Column(db.Date)

    completed = db.Column(
        db.Boolean,
        default=False
    )

    notes = db.Column(db.Text)

    user = db.relationship(
        "User",
        back_populates="goals"
    )

    def __repr__(self):
        return f"<Goal {self.title}>"

class ExpenseFrequency(Enum):
    """
    Frequency of recurring expenses.
    """

    DAILY = "Daily"

    WEEKLY = "Weekly"

    MONTHLY = "Monthly"

    YEARLY = "Yearly"

# ==========================================================
# Recurring Expense Model
# ==========================================================

class RecurringExpense(BaseModel):
    """
    Stores recurring expenses.
    """

    __tablename__ = "recurring_expenses"

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    category_id = db.Column(
        db.Integer,
        db.ForeignKey("categories.id"),
        nullable=False
    )

    title = db.Column(
        db.String(100),
        nullable=False
    )

    amount = db.Column(
    Numeric(12, 2),
    nullable=False
)

    frequency = db.Column(
        db.Enum(ExpenseFrequency),
        nullable=False
    )

    start_date = db.Column(
        db.Date,
        nullable=False
    )

    end_date = db.Column(
        db.Date
    )

    is_active = db.Column(
        db.Boolean,
        default=True
    )

    notes = db.Column(db.Text)

    user = db.relationship("User")
    category = db.relationship("Category")

    def __repr__(self):
        return f"<RecurringExpense {self.title}>"



# ==========================================================
# Notification Model
# ==========================================================

class Notification(BaseModel):
    """
    Stores user notifications.
    """

    __tablename__ = "notifications"

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    title = db.Column(
        db.String(150),
        nullable=False
    )

    message = db.Column(
        db.Text,
        nullable=False
    )

    notification_type = db.Column(
        db.String(30),
        nullable=False
    )

    is_read = db.Column(
        db.Boolean,
        default=False
    )

    user = db.relationship(
        "User",
        back_populates="notifications"
    )

    def __repr__(self):
        return f"<Notification {self.title}>"


# ==========================================================
# Activity Log Model
# ==========================================================

class ActivityLog(BaseModel):
    """
    Stores user activity.
    """

    __tablename__ = "activity_logs"

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    action = db.Column(
        db.String(150),
        nullable=False
    )

    ip_address = db.Column(
        db.String(50)
    )

    user_agent = db.Column(
        db.Text
    )

    user = db.relationship(
        "User",
        back_populates="activity_logs"
    )

    def __repr__(self):
        return f"<ActivityLog {self.action}>"





# ==========================================================
# Setting Model
# ==========================================================

class Setting(BaseModel):
    """
    Stores user preferences.
    """

    __tablename__ = "settings"

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False,
        unique=True
    )

    dark_mode = db.Column(
        db.Boolean,
        default=False
    )

    currency = db.Column(
        db.String(10),
        default="INR"
    )

    theme = db.Column(
        db.String(30),
        default="default"
    )

    email_notifications = db.Column(
        db.Boolean,
        default=True
    )

    budget_alerts = db.Column(
        db.Boolean,
        default=True
    )

    user = db.relationship(
        "User",
        back_populates="settings"
    )

    def __repr__(self):
        return f"<Setting User={self.user_id}>"



from app.extensions import db
from .models import BaseModel


class SavingsTransaction(BaseModel):
    __tablename__ = "savings_transactions"

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    savings_id = db.Column(
        db.Integer,
        db.ForeignKey("savings.id"),
        nullable=False
    )

    amount = db.Column(
        db.Numeric(12, 2),
        nullable=False
    )

    transaction_type = db.Column(
        db.String(30),
        nullable=False
    )

    description = db.Column(
        db.String(255)
    )

    transaction_date = db.Column(
        db.Date,
        nullable=False
    )

    savings = db.relationship(
        "Savings",
        back_populates="transactions"
    )

    user = db.relationship("User")