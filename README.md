DATABASE: Personal Finance Manager

BASE MODEL
-----------
All tables inherit:
- id (PK)
- created_at
- updated_at

====================================================
TABLE: User
====================================================
Columns:
- id (PK)
- username (unique)
- email (unique)
- password_hash
- is_active
- is_verified
- last_login
- failed_login_attempts
- locked_until
- reset_token
- reset_token_expires
- email_verification_token
- email_verified_at

Relationships:
1:1 -> Profile
1:1 -> Setting
1:N -> MonthlyFinance
1:N -> Category
1:N -> MonthlyBudget
1:N -> Expense
1:N -> Savings
1:N -> Investment
1:N -> FixedDeposit
1:N -> Goal
1:N -> Notification
1:N -> ActivityLog

====================================================
TABLE: Profile
====================================================
Columns:
- id
- user_id (FK -> User.id)
- full_name
- phone
- date_of_birth
- occupation
- profile_picture
- emergency_contact

Relationship:
N:1 -> User

====================================================
TABLE: MonthlyFinance
====================================================
Columns:
- id
- user_id (FK -> User.id)
- year
- month
- monthly_income
- pocket_money
- target_savings
- currency
- budget_locked

Constraints:
UNIQUE(user_id, year, month)

Relationship:
N:1 -> User

====================================================
TABLE: Category
====================================================
Columns:
- id
- user_id (FK -> User.id)
- name
- icon
- color
- is_default

Constraints:
UNIQUE(user_id, name)

Relationships:
N:1 -> User
1:N -> Expense
1:N -> MonthlyBudget
1:N -> RecurringExpense

====================================================
TABLE: MonthlyBudget
====================================================
Columns:
- id
- user_id (FK -> User.id)
- category_id (FK -> Category.id)
- year
- month
- allocated_amount

Constraints:
UNIQUE(user_id, category_id, year, month)

Relationships:
N:1 -> User
N:1 -> Category

====================================================
TABLE: Expense
====================================================
Columns:
- id
- user_id (FK -> User.id)
- category_id (FK -> Category.id)
- amount
- expense_date
- merchant
- payment_method
- notes
- receipt
- location

Relationships:
N:1 -> User
N:1 -> Category

====================================================
TABLE: Savings
====================================================
Columns:
- id
- user_id (FK -> User.id)
- name
- type
- amount
- current_value
- purchase_date
- interest_rate
- maturity_date
- notes

Relationship:
N:1 -> User

====================================================
TABLE: Investment
====================================================
Columns:
- id
- user_id (FK -> User.id)
- name
- investment_type
- invested_amount
- current_value
- purchase_date
- notes

Relationship:
N:1 -> User

====================================================
TABLE: FixedDeposit
====================================================
Columns:
- id
- user_id (FK -> User.id)
- bank_name
- fd_amount
- interest_rate
- start_date
- maturity_date
- maturity_amount
- penalty
- notes

Relationship:
N:1 -> User

====================================================
TABLE: Goal
====================================================
Columns:
- id
- user_id (FK -> User.id)
- title
- target_amount
- saved_amount
- target_date
- completed
- notes

Relationship:
N:1 -> User

====================================================
TABLE: RecurringExpense
====================================================
Columns:
- id
- user_id (FK -> User.id)
- category_id (FK -> Category.id)
- title
- amount
- frequency
- start_date
- end_date
- is_active
- notes

Relationships:
N:1 -> User
N:1 -> Category

====================================================
TABLE: Notification
====================================================
Columns:
- id
- user_id (FK -> User.id)
- title
- message
- notification_type
- is_read

Relationship:
N:1 -> User

====================================================
TABLE: ActivityLog
====================================================
Columns:
- id
- user_id (FK -> User.id)
- action
- ip_address
- user_agent

Relationship:
N:1 -> User

====================================================
TABLE: Setting
====================================================
Columns:
- id
- user_id (FK -> User.id)
- dark_mode
- currency
- theme
- email_notifications
- budget_alerts

Relationship:
N:1 -> User (1:1)

====================================================
RELATIONSHIP SUMMARY
====================================================

User
├── Profile (1:1)
├── Setting (1:1)
├── MonthlyFinance (1:N)
├── Category (1:N)
│   ├── Expense (1:N)
│   ├── MonthlyBudget (1:N)
│   └── RecurringExpense (1:N)
├── Savings (1:N)
├── Investment (1:N)
├── FixedDeposit (1:N)
├── Goal (1:N)
├── Notification (1:N)
└── ActivityLog (1:N)