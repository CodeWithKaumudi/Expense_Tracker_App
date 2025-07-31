from django.urls import path
from . import views
from django.contrib.auth import views as auth_views # Import Django's built-in auth views

urlpatterns = [
    path('', views.expense_tracker_page, name='expense_tracker_page'),
    path('api/expenses/', views.expenses_api, name='expenses_api'),
    path('api/expenses/<int:pk>/', views.expense_detail_api, name='expense_detail_api'),
    path('api/auth-status/', views.auth_status, name='auth_status'), # Ensure this line is present and correct

    # Custom login view (using Django's AuthenticationForm)
    path('login/', views.login_view, name='login'),
    # Django's built-in logout view (can handle POST for AJAX logout)
    path('logout/', auth_views.LogoutView.as_view(), name='logout'), # Removed next_page as JS handles redirect
]
