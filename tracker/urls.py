from django.urls import path
from . import views

urlpatterns = [
    path("", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("delete/<int:pk>/", views.delete_transaction, name="delete_transaction"),
    path("register/", views.register_view, name="register"),
    path('export/', views.export_csv, name='export_csv'),
    path('manage-categories/', views.manage_categories, name='manage_categories'),
    path('edit/<int:pk>/', views.edit_transaction, name='edit_transaction'),



]