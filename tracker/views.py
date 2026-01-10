import json
from django.http import HttpResponse, JsonResponse
from datetime import date, timedelta, datetime
import time
from django.utils import timezone  
from django.db.models import Sum
from django.db import IntegrityError 
from django.contrib import messages 
from django.shortcuts import render, redirect

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.utils import PlotlyJSONEncoder

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import render, redirect, get_object_or_404

from .forms import LoginForm, TransactionForm, FilterForm
from .models import Transaction, SavingsGoal, MonthlyBudget, Category

# ✅ ADD THIS: Define Default/Protected Categories
PROTECTED_CATEGORIES = [
    'Food', 'Transport', 'Bills', 'Shopping', 'Entertainment', 
    'Education', 'Healthcare', 'Travel', 'Gifts', 'Utilities', 
    'Insurance', 'Salary', 'Rent'
]

# ✅ HELPER FUNCTION: Ensures defaults exist in DB before rendering anything
def ensure_default_categories(user):
    """
    This function checks if default categories exist in the database.
    If any are missing, it creates them immediately.
    This ensures that 'Add Transaction' dropdown always has default options.
    """
    default_categories = ['Food', 'Transport', 'Bills', 'Shopping', 'Entertainment', 
                         'Education', 'Healthcare', 'Travel', 'Gifts', 'Utilities', 
                         'Insurance', 'Salary', 'Rent']
    
    for name in default_categories:
        Category.objects.get_or_create(user=user, name=name)

def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    form = LoginForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        username = form.cleaned_data["username"]
        pin = form.cleaned_data["pin"]
        
        # ✅ FIX: Use PIN as PASSWORD for Django auth
        user = authenticate(request, username=username, password=pin)
        if user is not None:
            login(request, user)
            request.session['dashboard_filter'] = {}
            return redirect("dashboard")
        else:
            # ✅ Add error message
            form.add_error(None, "Invalid username or PIN")
    return render(request, "tracker/login.html", {"form": form})

def logout_view(request):
    logout(request)
    # Clear filter session on logout
    request.session['dashboard_filter'] = {}
    
    # ✅ FIX: Clear messages so "Category deleted" doesn't show on login screen
    storage = messages.get_messages(request)
    storage.used = True
    
    return redirect("login")

def register_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        pin = request.POST.get("pin")
        pin_confirm = request.POST.get("pin_confirm")
        
        if pin != pin_confirm:
            pass
        elif User.objects.filter(username=username).exists():
            pass
        elif len(pin) != 6 or not pin.isdigit():
            pass
        else:
            user = User.objects.create_user(username=username, email=email, password=pin)
            
            # ✅ ROBUST FIX: Always create default categories for new user
            ensure_default_categories(user)
                
            return redirect("login")
    
    return render(request, "tracker/register.html")

def date_to_string(obj):
    """Convert date objects to strings for JSON serialization"""
    if isinstance(obj, date):
        return obj.isoformat()
    raise TypeError(f"Object of type {type(obj)} is not JSON serializable")

@login_required
def dashboard(request):
    # ✅ ROBUST FIX: Ensure defaults exist in DB before rendering form
    # This runs every time dashboard loads, fixing potential "missing categories" issue.
    ensure_default_categories(request.user)

    # 1. HANDLE FILTER FORM & SESSION
    # SIMPLIFIED FIX: Always ensure we have an initial value. 
    # If GET has 'period', use it. Otherwise, default to 'all'.
    initial_period = request.GET.get('period', 'all')
    
    if request.method == 'GET' and request.GET:
        filter_form = FilterForm(request.GET, initial={'period': initial_period})
    else:
        # Restore from session if no GET params
        filter_data = request.session.get('dashboard_filter', {})
        # Convert date strings back to date objects for form validation
        cleaned_data = {}
        for key, value in filter_data.items():
            if isinstance(value, str) and value.count('-') == 2: # Likely a date
                try:
                    cleaned_data[key] = datetime.strptime(value, '%Y-%m-%d').date()
                except ValueError:
                    cleaned_data[key] = value # Keep as string if invalid
            else:
                cleaned_data[key] = value
        
        # Use session data if available, else default to 'all'
        initial_data = cleaned_data if cleaned_data else {'period': 'all'}
        filter_form = FilterForm(initial=initial_data)

    # -----------------------------------------------------------------
    # FIX: FETCH CATEGORIES FIRST to update Add Transaction Dropdown
    # -----------------------------------------------------------------
    categories = Category.objects.filter(user=request.user).order_by('name')
    
    # Initialize transaction form
    tx_form = TransactionForm(request.POST or None)
    
    # CRITICAL FIX: Inject fetched categories into form's category field.
    # This ensures that new categories added in Settings appear in dropdown immediately.
    if tx_form and 'category' in tx_form.fields:
        tx_form.fields['category'].queryset = categories
    # -----------------------------------------------------------------

    # 2. HANDLE AJAX BUDGET/GOAL SAVES
    if request.method == "POST" and request.headers.get('content-type', '').startswith('application/json'):
        data = json.loads(request.body)
        
        if 'budget' in data:
            today = timezone.now()
            month_date = date(today.year, today.month, 1)
            budget_obj, created = MonthlyBudget.objects.update_or_create(
                user=request.user,
                month=month_date,
                defaults={'amount': float(data['budget'])}
            )
        
        if 'goal' in data:
            total_income = Transaction.objects.filter(user=request.user, type='income').aggregate(total=Sum('amount'))['total'] or 0
            total_expense = Transaction.objects.filter(user=request.user, type='expense').aggregate(total=Sum('amount'))['total'] or 0
            actual_savings = total_income - total_expense
            
            goal_obj, created = SavingsGoal.objects.update_or_create(
                user=request.user,
                defaults={
                    'target_amount': float(data['goal']), 
                    'saved_so_far': actual_savings
                }
            )
        
        return JsonResponse({'status': 'success'})

    # 3. HANDLE NEW TRANSACTION ADD
    if request.method == "POST" and tx_form.is_valid():
        obj = tx_form.save(commit=False)
        obj.user = request.user
        obj.save()
        
        # Clear session filter so user sees the new transaction immediately
        request.session['dashboard_filter'] = {}
        return redirect("dashboard")

    # 4. APPLY FILTERING TO QUERYSET
    today = date.today()
    qs = Transaction.objects.filter(user=request.user).order_by('-date')

    if filter_form.is_valid():
        period = filter_form.cleaned_data["period"]
        
        if period == "this_month":
            start = today.replace(day=1)
            qs = Transaction.objects.filter(user=request.user, date__gte=start).order_by('-date')
        elif period == "last_month":
            first_this_month = today.replace(day=1)
            last_month_end = first_this_month - timedelta(days=1)
            last_month_start = last_month_end.replace(day=1)
            qs = Transaction.objects.filter(user=request.user, date__gte=last_month_start, date__lte=last_month_end).order_by('-date')
        elif period == "all":
            qs = Transaction.objects.filter(user=request.user).order_by('-date')
        elif period == "custom":
            start_date = filter_form.cleaned_data.get("start_date")
            end_date = filter_form.cleaned_data.get("end_date")
            base_qs = Transaction.objects.filter(user=request.user)
            if start_date:
                base_qs = base_qs.filter(date__gte=start_date)
            if end_date:
                base_qs = base_qs.filter(date__lte=end_date)
            qs = base_qs.order_by('-date')

        # Save valid filter to session
        session_data = {}
        for key, value in filter_form.cleaned_data.items():
            if isinstance(value, date):
                session_data[key] = value.isoformat()
            else:
                session_data[key] = value
        request.session['dashboard_filter'] = session_data

    # 5. CALCULATE AGGREGATES (Charts/Stats)
    df = pd.DataFrame(list(qs.values("date", "category", "amount", "notes", "type")))
    total_income = total_expense = current_balance = 0
    pie_json = None
    highest_category = None
    avg_amount = 0
    total_transactions = qs.count()

    if not df.empty:
        income_df = df[df["type"] == "income"]
        expense_df = df[df["type"] == "expense"]
        total_income = float(income_df["amount"].sum())
        total_expense = float(expense_df["amount"].sum())
        current_balance = total_income - total_expense
        avg_amount = float(df["amount"].mean())

        if not expense_df.empty:
            cat_totals = expense_df.groupby("category")["amount"].sum().reset_index()
            highest_category = cat_totals.sort_values("amount", ascending=False)["category"].iloc[0]
            fig = px.pie(cat_totals, names="category", values="amount", title="Expenses by Category")
            pie_json = fig.to_json()

    # Use filtered 'qs' for recent transactions
    recent_transactions = qs[:5]

    # 6. TREND CHART DATA
    monthly_data = {}
    for t in qs:
        year_month = t.date.strftime('%Y-%m') 
        if year_month not in monthly_data:
            monthly_data[year_month] = {'income': 0.0, 'expense': 0.0}
        if t.type == 'income':
            monthly_data[year_month]['income'] += float(t.amount)
        else:
            monthly_data[year_month]['expense'] += float(t.amount)

    # Get LAST 6 months
    sorted_months = sorted(monthly_data.keys(), reverse=True)[:6]
    months_data = sorted_months
    income_trend = [monthly_data[m]['income'] for m in months_data]
    expense_trend = [monthly_data[m]['expense'] for m in months_data]

    trend_json = {
        'months': months_data,
        'income': income_trend,
        'expense': expense_trend,
        'total_income': total_income,
        'total_expense': total_expense
    }

    # 7. BUDGET AND GOAL DATA
    today = timezone.now()
    month_date = date(today.year, today.month, 1)
    budget = MonthlyBudget.objects.filter(user=request.user, month=month_date).first()
    savings_goal = SavingsGoal.objects.filter(user=request.user).first()

    # 8. PASS CATEGORIES TO TEMPLATE
    # categories variable was already fetched at the top of the function

    context = {
        "tx_form": tx_form,
        "filter_form": filter_form,
        "transactions": qs,
        "recent_transactions": recent_transactions,
        "total_income": total_income,
        "total_expense": total_expense,
        "current_balance": current_balance,
        "total_transactions": total_transactions,
        "avg_amount": avg_amount,
        "pie_json": pie_json,
        "highest_category": highest_category,
        "budget_amount": budget.amount if budget else 0,
        "goal_target": savings_goal.target_amount if savings_goal else 0,
        "goal_saved": savings_goal.saved_so_far if savings_goal else 0,
        "trend_data": json.dumps(trend_json, cls=PlotlyJSONEncoder),
        "categories": categories,
        # Pass existing messages (e.g., from category deletion errors)
        "messages": messages,
        # ✅ ADD THIS: Pass protected categories to template
        "protected_categories": PROTECTED_CATEGORIES,
    }
    return render(request, "tracker/dashboard.html", context)

@login_required
def delete_transaction(request, pk):
    tx = get_object_or_404(Transaction, pk=pk, user=request.user)
    tx.delete()
    return redirect("dashboard")

@login_required
def edit_transaction(request, pk):
    tx = get_object_or_404(Transaction, pk=pk, user=request.user)
    if request.method == "POST":
        form = TransactionForm(request.POST, instance=tx)
        if form.is_valid():
            form.save()
            return redirect("dashboard")  # Or AJAX response
    else:
        form = TransactionForm(instance=tx)
    return render(request, "tracker/edit_transaction.html", {"form": form})

@login_required
def export_csv(request):
    from django.utils import timezone
    import time
    
    transactions = Transaction.objects.filter(user=request.user).order_by('-date')
    
    data = []
    for t in transactions:
        data.append({
            'Date': t.date.strftime('%Y-%m-%d'),
            'Type': t.get_type_display().title(),
            'Category': t.category.title(),
            'Amount': f'₹{float(t.amount):,.2f}',
            'Notes': t.notes or ''
        })
    
    df = pd.DataFrame(data)
    
    response = HttpResponse(content_type='text/csv')
    filename = f"finance_tracker_{timezone.now().strftime('%Y%m%d_%H%M')}.csv"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    df.to_csv(path_or_buf=response, index=False, encoding='utf-8')
    return response

@login_required
def manage_categories(request):
    # ✅ DEBUGGING: Print to server console so you can see what happens
    print(f"--- MANAGE CATEGORIES CALLED ---")
    print(f"User: {request.user.username}")
    print(f"POST Data: {request.POST}")
    
    # Fetch all categories (Defaults + Custom) belonging to user
    categories = Category.objects.filter(user=request.user).order_by('name')
    print(f"Found {categories.count()} categories.")
    
    if request.method == "POST":
        action = request.POST.get('action')
        print(f"Action: {action}")
        
        if action == 'add_category':
            name = request.POST.get('category_name', '').strip()
            print(f"Adding category: {name}")
            # FIXED: Removed restriction. Can add ANY category (default or custom)
            if name:
                if not Category.objects.filter(user=request.user, name__iexact=name).exists():
                    Category.objects.create(user=request.user, name=name)
                    messages.success(request, f'Category "{name}" added successfully.')
                    print(f"Created category {name}")
                else:
                    messages.error(request, 'Category already exists.')
            return redirect("dashboard")
            
        elif action == 'delete_category':
            category_id = request.POST.get('category_id')
            print(f"Deleting category ID: {category_id}")
            try:
                cat = Category.objects.get(id=category_id, user=request.user)
                
                # ✅ FIX: Check if category is Protected (Default)
                if cat.name in PROTECTED_CATEGORIES:
                    messages.error(request, f"'{cat.name}' is a default category and cannot be deleted.")
                    return redirect("dashboard")

                # ✅ FIX: Catch IntegrityError (Protected Category - used in transactions)
                cat.delete()
                print(f"Successfully deleted category {cat.name}")
                messages.success(request, f'Category "{cat.name}" deleted successfully.')
            except IntegrityError as e:
                # ✅ FIX: This happens if category is used in transactions
                print(f"IntegrityError: Cannot delete category {cat.name}. Error: {e}")
                messages.error(request, f'Cannot delete "{cat.name}" because it is used in existing transactions. Please delete those transactions first.')
                return redirect("dashboard")
            except Category.DoesNotExist:
                print(f"Category DoesNotExist. ID: {category_id}")
                messages.error(request, 'Category not found or already deleted.')
                return redirect("dashboard")
            
        elif action == 'restore_defaults':
            # Logic: Re-run the ensure function for this user.
            # This is a "hard refresh" of the category list.
            ensure_default_categories(request.user)
            messages.success(request, 'Default categories restored.')
            return redirect("dashboard")

        elif action == 'reset_all_data':
            print("Resetting all data...")
            Transaction.objects.filter(user=request.user).delete()
            MonthlyBudget.objects.filter(user=request.user).delete()
            SavingsGoal.objects.filter(user=request.user).delete()
            Category.objects.filter(user=request.user).delete()
            messages.success(request, 'All data reset successfully.')
            return redirect("dashboard")
    
    return redirect("dashboard")