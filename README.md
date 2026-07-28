# Fynix - Personal Finance Management System

## Overview

**Fynix** is a modern personal finance management application built using **Flask**. The objective of the project is to help users efficiently manage their monthly finances, budgets, expenses, savings, and gain insights into their spending habits through an intuitive dashboard.

Unlike a simple expense tracker, Fynix is being designed as a complete financial planning platform where users can plan finances month-by-month, analyse spending patterns, and eventually receive AI-powered financial insights.

---

# Technology Stack

## Backend

* Python
* Flask
* SQLAlchemy ORM
* Flask-Login
* Flask-WTF
* Jinja2
* SQLite (Development)

## Frontend

* HTML5
* Bootstrap 5
* CSS
* JavaScript (Minimal)

## Database

* SQLite
* Alembic Migrations

---

# Features Completed

---

## 1. User Authentication

Implemented:

* User Registration
* User Login
* Secure Logout
* Password Hashing
* Session Management
* Authentication Protection

---

## 2. User Profile

Implemented:

* Profile Management
* Update Personal Information
* Profile Picture Support
* Currency Preference

---

## 3. Expense Categories

Implemented:

* Create Categories
* Edit Categories
* Delete Categories
* User-specific Categories
* Category Validation

Examples:

* Food
* Rent
* Groceries
* Electricity
* EMI
* Savings
* Subscriptions

---

## 4. Monthly Finance Module

Implemented:

Each month has its own financial planning record containing:

* Year
* Month
* Monthly Income
* Pocket Money
* Target Savings
* Currency
* Available Budget Calculation

Database Constraint:

One Monthly Finance record per:

(User + Year + Month)

Example:

2026 July

2026 August

2026 September

Each month is stored independently.

---

## 5. Monthly Budget Module

Implemented:

Each category can have its own monthly budget.

Database Structure:

Monthly Budget consists of:

* User
* Category
* Year
* Month
* Budget Amount

Unique Constraint:

(User + Category + Year + Month)

This allows:

Food → July

Food → August

Food → September

Each budget is stored independently.

Implemented Features:

* Add Budget
* Edit Budget
* Delete Budget
* Budget Allocation Validation
* Total Budget Calculation
* Budget List

---

## 6. Dashboard

Implemented:

Dashboard currently displays:

* Financial Summary
* Category Statistics
* Budget Alerts
* Recent Expenses
* Daily Statistics

The dashboard also includes:

* Month Selector
* Year Selector

---

## 7. Budget Validation

Implemented:

Before allocating a budget:

Available Budget

=

Monthly Income

*

Target Savings

Validation ensures users cannot allocate budgets exceeding the available budget.

---

## 8. Budget Alerts

Implemented:

Dashboard warns users when categories approach or exceed allocated limits.

---

## 9. Expense Tracking

Implemented:

* Expense Entry
* Expense Listing
* Category Assignment
* Monthly Filtering
* Recent Expenses Widget

---

## 10. Database Design

Implemented Models

* User
* Profile
* Category
* Monthly Finance
* Monthly Budget
* Expense

Relationships have been established using SQLAlchemy ORM.

---

# Current Architecture

Current Flow

Dashboard

↓

Monthly Finance

↓

Monthly Budget

↓

Expenses

↓

Reports

Although functional, this architecture is currently being refactored to support true monthly planning.

---

# Current Development Status

The project is currently undergoing an architectural improvement.

### Problem Identified

Originally, the dashboard relied on the current system month (`datetime.now()`) to determine the active financial period.

This caused issues such as:

* Difficulty planning future months
* Budgets being tied to the current month
* Editing financial records instead of selecting different months

---

# Refactoring in Progress

The application is now being redesigned around a **Selected Financial Period**.

New Concept:

Selected Month

↓

Monthly Finance

↓

Monthly Budget

↓

Expenses

↓

Dashboard

↓

Reports

Instead of modifying the current month, users will simply switch between months.

---

# Planned Improvements

## Phase 1 — Monthly Planning System

Implement:

* Monthly Plans List
* Create New Month
* Edit Existing Month
* Independent Monthly Records

Example:

July 2026

August 2026

September 2026

Each month will have its own:

* Finance
* Budgets
* Expenses

---

## Phase 2 — Global Period Selector

A single period selector will control the entire application.

Example:

Current Period

August 2026

Changing the selected period will automatically refresh:

* Dashboard
* Budgets
* Expenses
* Reports
* Analytics

---

## Phase 3 — Monthly Budget Refactor

Current Work:

* Remove dependency on current system date.
* Connect budget operations with the selected period.
* Allow budget planning for future months.
* Keep budgets independent across months.

---

## Phase 4 — Reporting System

Planned Features

* Monthly Reports
* Yearly Reports
* Custom Date Range
* Category-wise Analysis
* Spending Trends

---

## Phase 5 — Analytics

Planned:

* Spending Charts
* Monthly Comparisons
* Savings Trends
* Expense Heatmaps
* Financial Health Score

---

## Phase 6 — AI Features

Future Enhancements

* AI Spending Insights
* Budget Recommendations
* Expense Predictions
* Monthly Financial Summary
* Smart Saving Suggestions

---

## Phase 7 — Quality of Life Features

Planned:

* Copy Previous Month Budgets
* Recurring Expenses
* Recurring Income
* Recurring Bills
* Notifications
* Goal Tracking

---

# Current Progress Summary

Completed

* Authentication System
* User Profile
* Category Management
* Monthly Finance
* Monthly Budget
* Expense Tracking
* Dashboard
* Budget Validation
* Budget Alerts
* Database Design

Currently Working On

* Monthly Planning Architecture
* Global Period Selection
* Budget Refactoring
* Dashboard Refactoring

Upcoming Features

* Reports
* Analytics
* AI Insights
* Recurring Transactions
* Financial Goals
* Copy Previous Month Budgets

---

# Vision

Fynix aims to become a complete personal finance platform that enables users to:

* Plan finances months in advance.
* Track daily spending.
* Compare financial performance over time.
* Receive intelligent budgeting recommendations.
* Manage personal finances from a single, unified dashboard.

The long-term goal is to build a scalable and modular finance management system capable of supporting advanced analytics and AI-driven financial assistance while maintaining a clean and user-friendly interface.
