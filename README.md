# day 1

Fynix - Personal Expense Tracker (Development Context)
Project Overview

We are building a production-quality Personal Expense Tracker Web Application named Fynix.

The project is being developed exactly like a real software company, module by module.

We are not generating everything at once.

We complete one feature entirely before moving to the next.

Tech Stack
Backend
Python
Flask
Flask Blueprints
SQLAlchemy ORM
Flask-Migrate
Flask-Login
Flask-WTF
Flask-Limiter
Flask-Talisman (later)
python-dotenv
Frontend
HTML
Bootstrap 5
Jinja2
Vanilla JavaScript
Database
SQLite
Development Philosophy

We decided on the following approach.

Phase 1

Goal:

Build a 100% working MVP.

Priority:

Working features
Secure code
Clean architecture
MVC
Service Layer
PEP8
SOLID principles
Testing every module before moving to the next

No unnecessary optimizations.

Phase 2

After Phase 1 is complete we will improve:

FinancialCycle architecture
Generic upload manager
Generic validators
Better dashboard
Better UI/UX
Better analytics
Performance
Docker
CI/CD
Refactoring
Folder Structure

Current project structure follows Flask Blueprints.

app/
│
├── forms/
├── models.py
├── routes/
├── services/
├── templates/
├── static/
├── utils/
├── validators/
├── extensions.py
├── config.py
└── __init__.py
Current Architecture

We agreed to follow

Route
      ↓
Service
      ↓
Model
      ↓
Database

No SQL inside routes.

Business logic stays inside services.

Authentication Module

Authentication is approximately 95% complete.

Completed:

User Registration
Login
Logout
Remember Me
Password Hashing
Flask Login
Flask-WTF
CSRF Protection
Rate Limiting
Account Lock
Flash Messages
Password Validation
User Loader

Account lock:

Lock after 5 failed login attempts.
Unlock automatically after 15 minutes.

Password validation requires:

Minimum 10 characters
Uppercase
Lowercase
Number
Special character

Pending (Phase 1 end):

Password Reset Email
Email Verification
Session Timeout
Authentication Templates

Completed:

templates/
│
├── base.html
│
└── auth/
    ├── login.html
    ├── register.html
    ├── forgot_password.html
    └── reset_password.html
Utility Modules

Created

password_validator.py

Reusable WTForms validator.

Instead of repeating regex in every form.

Used for

Registration
Password Change
Password Reset
file_upload.py

Created upload utility for

Profile Pictures

Currently supports

JPG
JPEG
PNG
WEBP

Generates UUID filenames.

Deletes old profile picture when replaced.

Phase 2:

Will become a generic upload manager.

Database

Using

SQLAlchemy
Flask-Migrate

We encountered migration issues several times.

Finally fixed.

We agreed:

No unnecessary database redesign during Phase 1.

Only use migrations.

Profile Module

We started Module 2.

Current status:

Completed
Forms

Created

profile_forms.py

Contains

ProfileForm

Fields

Full Name
Phone
DOB
Occupation
Emergency Contact
Profile Picture

ChangePasswordForm

Contains

Current Password
New Password
Confirm Password
Profile Service

Created

profile_service.py

Contains

get_profile()
update_profile()
change_password()

Business logic only.

No SQL in routes.

Routes

Created

profile.py

Routes

/profile
/profile/edit
/profile/change-password

Protected using

@login_required
Templates

Created

templates/profile/

profile.html

edit_profile.html

change_password.html

Simple Bootstrap templates.

UI improvements postponed until Phase 2.

Profile Model Fix

Originally

full_name

phone

were

nullable=False

This caused

IntegrityError

NOT NULL constraint failed

Reason

User logs in before filling profile.

Solution

Changed to

nullable=True

Database migrated successfully.

Validation still happens through WTForms.

Profile Picture

Default

default.png

Stored inside

static/uploads/profiles/

If user uploads another picture

Old picture is automatically deleted.

Login Flow

Current flow

Register
      ↓
Login
      ↓
Profile Completed?
      ↓
No
      ↓
Edit Profile
      ↓
Dashboard

Currently checking

profile.full_name

profile.phone

Later

We plan to create

@profile_completed_required

decorator during Phase 2.

Current Module Progress

Module 1

Authentication

Approximately

95%

Complete.

Module 2

Profile

Current status

Model ✅
Forms ✅
Routes ✅
Services ✅
Templates ✅
Profile Update ✅
Database Migration ✅

Need to test

Profile Picture Upload
Change Password
Edit Profile
View Profile

Then Module 2 will be complete.

Future Roadmap

Module 3

Category Management

Default Categories
Add Category
Edit Category
Delete Category
Category Color
Category Icon

Then

Module 4

Monthly Budget

Then

Module 5

Expense CRUD

Then

Dashboard

Then

Savings

Goals

Investments

FD Tracker

Analytics

Settings

Export

Important Decisions

We intentionally postponed these to Phase 2

FinancialCycle architecture
Generic upload manager
Repository Pattern
Generic validators
Advanced dashboard
UI redesign
Animations
Glassmorphism
Performance optimization
Docker
CI/CD

Reason

We want to complete a fully working MVP first.

Coding Rules

We agreed to follow these rules throughout the project:

Follow MVC architecture.
Use Flask Blueprints.
Use a Service Layer for business logic.
Keep routes thin.
Follow SOLID principles.
Follow PEP 8.
Write reusable code.
Never hardcode secrets.
Use .env for configuration.
Use SQLAlchemy ORM only.
Never place SQL or business logic in templates.
Build and fully test one module before starting the next.
Improve architecture and UI only after the MVP is complete.