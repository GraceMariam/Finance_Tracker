## A modern, responsive Personal Finance Tracker web application built with Django. Manage expenses, track budgets, and achieve savings goals efficiently with a beautiful dashboard interface.

## Features
🔐 Dual Authentication: Secure login via PIN or Google OAuth (Social Sign-In).
📊 Visual Analytics: Interactive income/expense charts using Plotly.js.
🍰 Expense Breakdown: Dynamic pie charts showing spending by category.
🎯 Goal Setting: Set and track savings goals with progress bars.
💾 CSV Export: Download transaction history for offline analysis.
📱 Fully Responsive: Optimized design for Mobile, Tablet, and Desktop.
🔒 Protected Categories: Default categories (Food, Rent, etc.) cannot be deleted.
✨ Glassmorphism UI: Modern, clean aesthetic using gradients and blur effects.

## Tech Stack
Backend: Django 6.0.1
Frontend: Bootstrap 5.3.3
Charts: Plotly 2.35.2
Auth: Django Allauth
Icons: FontAwesome & Emojis
Database: SQLite

## Prerequisites
-Python 3.10 or higher
-pip package manager

1. Clone the Repository
git clone https://github.com/GraceMariam/Finance_Tracker.git
2. Setup Virtual Environment
Create virtual environment
   python -m venv venv
Activate (Windows)
   venv\Scripts\activate
Activate (Mac/Linux)
   source venv/bin/activate
3. Install Dependencies
   pip install -r requirements.txt
4. Run Migrations
   python manage.py migrate
5. Create Superuser
   python manage.py createsuperuser
6. Run Server
   python manage.py runserver


## Dashboard Overview
The dashboard provides a real-time view of your financial health:
-Overview Cards: Instant view of Total Income, Expenses, and Balance.
-Filter System: Filter transactions by This Month, Last Month, or Custom Dates.
-Budget Meter: Visual progress bar to track spending against monthly limits.

## Authentication & Security
This project supports two methods of authentication:
-PIN Login: Traditional username and 6-digit PIN.
-Google OAuth: Secure "Continue with Google" integration using django-allauth.
Note: For Google OAuth to work in production, DEBUG must be set to False and proper Client Secrets must be configured.



