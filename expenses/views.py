from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import AuthenticationForm
from .models import Expense, Category
import json
from decimal import Decimal
from datetime import datetime

# Render the main expense tracker page
@login_required
def expense_tracker_page(request):
    return render(request, 'expenses/index.html')

# API to check authentication status
def auth_status(request):
    if request.user.is_authenticated:
        return JsonResponse({'is_authenticated': True, 'username': request.user.username})
    else:
        return JsonResponse({'is_authenticated': False})

# Basic login view for AJAX requests
@csrf_exempt # WARNING: For production, ensure proper CSRF token handling for AJAX POST.
def login_view(request):
    if request.method == 'POST':
        # --- NEW DIAGNOSTIC PRINT START ---
        print(f"DEBUG: Raw request body: {request.body}")
        # --- NEW DIAGNOSTIC PRINT END ---
        try:
            # --- FIX START ---
            # Data is coming as URL-encoded form data, not JSON.
            # Access it directly from request.POST
            username = request.POST.get('username')
            password = request.POST.get('password')
            # --- FIX END ---

            # --- DIAGNOSTIC PRINTS START ---
            print(f"DEBUG: Received login attempt for username: '{username}'")
            print(f"DEBUG: Received password: '{password}' (for security, do not log in production!)")
            # --- DIAGNOSTIC PRINTS END ---

        except Exception as e: # Catch any potential errors during data extraction
            print(f"DEBUG: Error extracting data from request.POST: {e}")
            return JsonResponse({'error': 'Invalid request data'}, status=400)


        user = authenticate(request, username=username, password=password)

        # --- DIAGNOSTIC PRINTS START ---
        print(f"DEBUG: Result of authenticate: {user}")
        # --- DIAGNOSTIC PRINTS END ---

        if user is not None:
            login(request, user)
            return JsonResponse({'message': 'Login successful', 'username': user.username})
        else:
            return JsonResponse({'error': 'Invalid username or password'}, status=400)
    # If it's a GET request, render the traditional login page (or redirect if already logged in)
    elif request.method == 'GET':
        if request.user.is_authenticated:
            return redirect('expense_tracker_page')
        form = AuthenticationForm()
        return render(request, 'expenses/login.html', {'form': form})
    return JsonResponse({'error': 'Method not allowed'}, status=405)


# API to list and add expenses
@csrf_exempt # WARNING: For production, you must handle CSRF tokens properly for POST requests.
@login_required
def expenses_api(request):
    if request.method == 'GET':
        expenses = Expense.objects.filter(user=request.user)
        data = [{
            'id': expense.id,
            'description': expense.description,
            'amount': str(expense.amount), # Convert Decimal to string for JSON
            'date': expense.date.isoformat(),
            'category': expense.category.name if expense.category else 'Other', # Default to 'Other' if category is null
        } for expense in expenses]
        return JsonResponse({'expenses': data})

    elif request.method == 'POST':
        try:
            data = json.loads(request.body)
            description = data.get('description')
            amount = Decimal(data.get('amount'))
            date_str = data.get('date')
            category_name = data.get('category')

            date_obj = datetime.strptime(date_str, '%Y-%m-%d').date()

            category, created = Category.objects.get_or_create(name=category_name)

            expense = Expense.objects.create(
                user=request.user,
                description=description,
                amount=amount,
                date=date_obj,
                category=category
            )
            return JsonResponse({
                'id': expense.id,
                'description': expense.description,
                'amount': str(expense.amount),
                'date': expense.date.isoformat(),
                'category': expense.category.name,
            }, status=201)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)

# API to update and delete a single expense
@csrf_exempt # WARNING: For production, you must handle CSRF tokens properly for PUT/DELETE requests.
@login_required
def expense_detail_api(request, pk):
    expense = get_object_or_404(Expense, pk=pk, user=request.user)

    if request.method == 'PUT':
        try:
            data = json.loads(request.body)
            expense.description = data.get('description', expense.description)
            expense.amount = Decimal(data.get('amount', expense.amount))
            expense.date = datetime.strptime(data.get('date', expense.date.isoformat()), '%Y-%m-%d').date()
            category_name = data.get('category', expense.category.name if expense.category else 'Other')
            category, created = Category.objects.get_or_create(name=category_name)
            expense.category = category
            expense.save()
            return JsonResponse({
                'id': expense.id,
                'description': expense.description,
                'amount': str(expense.amount),
                'date': expense.date.isoformat(),
                'category': expense.category.name,
            })
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)

    elif request.method == 'DELETE':
        expense.delete()
        return JsonResponse({'message': 'Expense deleted successfully'}, status=204)
