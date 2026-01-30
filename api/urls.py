from django.urls import path
from . import views

app_name = 'api'

urlpatterns = [
    path('metrics/', views.api_metrics, name='metrics'),
    path('alerts/', views.api_alerts, name='alerts'),
    path('security-events/', views.api_security_events, name='security_events'),
    path('vulnerabilities/', views.api_vulnerabilities, name='vulnerabilities'),
    path('pentest-tests/', views.api_pentest_tests, name='pentest_tests'),
    path('health/', views.health_check, name='health_check'),
]