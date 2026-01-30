from django.urls import path
from . import views

app_name = 'security'

urlpatterns = [
    path('login/', views.custom_login, name='login'),
    path('logout/', views.custom_logout, name='logout'),
    path('staff-login/', views.staff_login, name='staff_login'),
    path('staff-dashboard/', views.staff_dashboard, name='staff_dashboard'),
    path('staff/register/', views.staff_registration, name='staff_registration'),
    path('staff/management/', views.staff_management, name='staff_management'),
    path('events/', views.security_events, name='events'),
    path('logs/', views.login_logs, name='logs'),
]