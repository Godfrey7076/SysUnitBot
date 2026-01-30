from django.apps import AppConfig

class DashboardConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'dashboard'
    
    def ready(self):
        # Create test data on startup for development
        import os
        from . import views
        
        if os.environ.get('RUN_MAIN') and os.environ.get('DEBUG', '').lower() == 'true':
            try:
                views.create_test_data()
                print("Dashboard: Test data initialized")
            except Exception as e:
                print(f"Dashboard: Error initializing test data: {e}")