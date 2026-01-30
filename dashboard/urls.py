from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.dashboard, name='index'),
    path('metrics/', views.api_metrics, name='metrics'),
    path('alerts/', views.api_alerts, name='alerts'),
]