from datetime import date
from sqlalchemy import func

from app.models import (
    Expense,
    Income,
    MonthlyBudget,
)
from app.extensions import db

import os
import matplotlib.pyplot as plt

from collections import defaultdict

class ReportService:

    @staticmethod
    def generate(user_id, start_date, end_date):

        return {

            "summary": ReportService.get_summary(
                user_id,
                start_date,
                end_date
            ),

            "budget_analysis": ReportService.get_budget_analysis(
                user_id,
                start_date,
                end_date
            ),

            "expense_summary": ReportService.get_expense_summary(
                user_id,
                start_date,
                end_date
            ),

            "income_summary": ReportService.get_income_summary(
                user_id,
                start_date,
                end_date
            ),

            "spending_analysis": ReportService.get_spending_analysis(
                user_id,
                start_date,
                end_date
            ),

            "health_score": ReportService.get_health_score(
                user_id,
                start_date,
                end_date
            ),

            

        }

    @staticmethod
    def get_summary(user_id, start_date, end_date):

        total_income = (
            db.session.query(
                func.coalesce(func.sum(Income.amount), 0)
            )
            .filter(
                Income.user_id == user_id,
                Income.date >= start_date,
                Income.date <= end_date
            )
            .scalar()
        )

        total_expense = (
            db.session.query(
                func.coalesce(func.sum(Expense.amount), 0)
            )
            .filter(
                Expense.user_id == user_id,
                Expense.expense_date >= start_date,
                Expense.expense_date <= end_date
            )
            .scalar()
        )

        transactions = (
            Expense.query.filter(
                Expense.user_id == user_id,
                Expense.expense_date >= start_date,
                Expense.expense_date <= end_date
            ).count()
            +
            Income.query.filter(
                Income.user_id == user_id,
                Income.date >= start_date,
                Income.date <= end_date
            ).count()
        )

        return {

            "total_income": float(total_income),

            "total_expense": float(total_expense),

            "net_savings": float(total_income-total_expense),

            "transactions": transactions

        }

    @staticmethod
    def get_expense_summary(user_id, start_date, end_date):

        expenses = (
            Expense.query
            .filter(
                Expense.user_id == user_id,
                Expense.expense_date >= start_date,
                Expense.expense_date <= end_date
            )
            .order_by(
                Expense.expense_date.desc()
            )
            .all()
        )

        return expenses


    @staticmethod
    def get_income_summary(user_id, start_date, end_date):

        income = (
            Income.query
            .filter(
                Income.user_id == user_id,
                Income.date >= start_date,
                Income.date <= end_date
            )
            .order_by(Income.date.desc())
            .all()
        )

        return income

    @staticmethod
    def get_budget_analysis(user_id, start_date, end_date):

        budgets = MonthlyBudget.query.filter_by(
            user_id=user_id,
            year=start_date.year,
            month=start_date.month
        ).all()

        budget_analysis = []

        for budget in budgets:

            spent = (
                db.session.query(
                    func.coalesce(func.sum(Expense.amount), 0)
                )
                .filter(
                    Expense.user_id == user_id,
                    Expense.category_id == budget.category_id,
                    Expense.expense_date >= start_date,
                    Expense.expense_date <= end_date
                )
                .scalar()
            )

            spent = float(spent)

            budget_amount = float(budget.allocated_amount)

            remaining = budget_amount - spent

            usage = (
                (spent / budget_amount) * 100
                if budget_amount > 0
                else 0
            )

            if usage < 80:
                status = "Under Budget"
            elif usage <= 100:
                status = "Near Limit"
            else:
                status = "Overspent"

            budget_analysis.append({

                "category": budget.category.name,

                "budget": budget_amount,

                "spent": spent,

                "remaining": remaining,

                "usage": round(usage, 2),

                "status": status

            })

        return budget_analysis

    @staticmethod
    def get_spending_analysis(user_id, start_date, end_date):

        expenses = (
            Expense.query
            .filter(
                Expense.user_id == user_id,
                Expense.expense_date >= start_date,
                Expense.expense_date <= end_date
            )
            .all()
        )

        if not expenses:

            return {
                "highest_spending_day": "-",
                "highest_spending_category": "-",
                "largest_expense": 0,
                "smallest_expense": 0,
                "average_expense": 0,
                "budget_used": 0
            }

        # Highest Spending Day
        daily_totals = {}

        for expense in expenses:
            daily_totals.setdefault(expense.expense_date, 0)
            daily_totals[expense.expense_date] += float(expense.amount)

        highest_day = max(
            daily_totals,
            key=daily_totals.get
        )

        # Highest Spending Category
        category_totals = {}

        for expense in expenses:

            category = expense.category.name

            category_totals.setdefault(category, 0)

            category_totals[category] += float(expense.amount)

        highest_category = max(
            category_totals,
            key=category_totals.get
        )

        # Largest Expense
        largest = max(
            expenses,
            key=lambda x: x.amount
        )

        # Smallest Expense
        smallest = min(
            expenses,
            key=lambda x: x.amount
        )

        # Average Expense
        average = (
            sum(float(e.amount) for e in expenses)
            /
            len(expenses)
        )

        # Budget Utilization
        total_budget = (
            db.session.query(
                func.coalesce(
                    func.sum(
                        MonthlyBudget.allocated_amount
                    ),
                    0
                )
            )
            .filter(
                MonthlyBudget.user_id == user_id,
                MonthlyBudget.year == start_date.year,
                MonthlyBudget.month == start_date.month
            )
            .scalar()
        )

        total_budget = float(total_budget)

        total_spent = sum(
            float(e.amount)
            for e in expenses
        )

        budget_used = 0

        if total_budget > 0:
            budget_used = (
                total_spent
                /
                total_budget
            ) * 100

        return {

            "highest_spending_day":
                highest_day.strftime("%d %b %Y"),

            "highest_spending_category":
                highest_category,

            "largest_expense":
                float(largest.amount),

            "smallest_expense":
                float(smallest.amount),

            "average_expense":
                round(average, 2),

            "budget_used":
                round(budget_used, 2)

        }

    @staticmethod
    def get_health_score(user_id, start_date, end_date):

        summary = ReportService.get_summary(
            user_id,
            start_date,
            end_date
        )

        budget_analysis = ReportService.get_budget_analysis(
            user_id,
            start_date,
            end_date
        )

        score = 0

        # -------------------------
        # Savings Rate (30 Points)
        # -------------------------

        if summary["total_income"] > 0:

            savings_rate = (
                summary["net_savings"]
                /
                summary["total_income"]
            ) * 100

            if savings_rate >= 30:
                score += 30

            elif savings_rate >= 20:
                score += 20

            elif savings_rate >= 10:
                score += 10

        # -------------------------
        # Budget Usage (30 Points)
        # -------------------------

        if budget_analysis:

            average_usage = sum(
                item["usage"]
                for item in budget_analysis
            ) / len(budget_analysis)

            if average_usage <= 80:
                score += 30

            elif average_usage <= 100:
                score += 20

            else:
                score += 10

        # -------------------------
        # Overspent Categories (20)
        # -------------------------

        overspent = sum(
            1
            for item in budget_analysis
            if item["status"] == "Overspent"
        )

        if overspent == 0:

            score += 20

        elif overspent <= 2:

            score += 10

        # -------------------------
        # Expense Ratio (20)
        # -------------------------

        if summary["total_income"] > 0:

            ratio = (
                summary["total_expense"]
                /
                summary["total_income"]
            ) * 100

            if ratio <= 70:
                score += 20

            elif ratio <= 90:
                score += 10

        # -------------------------
        # Rating
        # -------------------------

        if score >= 90:

            rating = "Excellent"

        elif score >= 75:

            rating = "Good"

        elif score >= 60:

            rating = "Average"

        else:

            rating = "Needs Improvement"

        return {

            "score": score,

            "rating": rating

        }

    '''@staticmethod
    def generate_category_pie_chart(user_id, start_date, end_date):

        expenses = (
            Expense.query
            .filter(
                Expense.user_id == user_id,
                Expense.expense_date >= start_date,
                Expense.expense_date <= end_date
            )
            .all()
        )

        totals = defaultdict(float)

        for expense in expenses:

            totals[expense.category.name] += float(expense.amount)

        if not totals:

            return None

        plt.figure(figsize=(6,6))

        plt.pie(
            totals.values(),
            labels=totals.keys(),
            autopct="%1.1f%%"
        )

        plt.title("Expense Distribution")

        chart_path = os.path.join(
            "app",
            "static",
            "reports",
            "charts",
            f"pie_{user_id}.png"
        )

        plt.savefig(
            chart_path,
            bbox_inches="tight"
        )

        plt.close()

        return f"reports/charts/pie_{user_id}.png" '''