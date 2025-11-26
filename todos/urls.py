"""
URL configuration for todos app.
"""
from django.urls import path
from . import views

app_name = 'todos'

urlpatterns = [
    # List and create
    path('', views.todo_list, name='todo_list'),
    path('create/', views.todo_create, name='todo_create'),
    
    # Detail, edit, delete
    path('<int:pk>/', views.todo_detail, name='todo_detail'),
    path('<int:pk>/edit/', views.todo_edit, name='todo_edit'),
    path('<int:pk>/delete/', views.todo_delete, name='todo_delete'),
    
    # Toggle completion status
    path('<int:pk>/toggle/', views.todo_toggle, name='todo_toggle'),
]

