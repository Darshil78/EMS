from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='root'),
    path('home/', views.index, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('all_employees/', views.all_employees, name='all_employees'),
    path('add_employee/', views.add_employee, name='add_employee'),
    path('view_employees/', views.view_employees, name='view_employees'),
    path('edit_employee/<int:id>/', views.edit_employee, name='edit_employee'),
    path('delete_employee/<int:id>/', views.delete_employee, name='delete_employee'),
    path('departments/', views.departments, name='departments'),
    path('attendance/', views.attendance, name='attendance'),
    path('requests/', views.requests, name='requests'),
    path('login/', views.user_login, name='login'),
    path('register/', views.register, name='register'),
    path('logout/', views.user_logout, name='logout'),
    path('reports/', views.reports, name='reports'),
]
