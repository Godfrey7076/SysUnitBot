from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from security.views import custom_login, custom_logout, staff_login, staff_dashboard
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('login/', custom_login, name='login'),
    path('logout/', custom_logout, name='logout'),
    path('staff-login/', staff_login, name='staff_login'),
    path('staff-dashboard/', staff_dashboard, name='staff_dashboard'),
    path('dashboard/', include('dashboard.urls')),
    path('security/', include('security.urls')),
    path('pentest/', include('pentest.urls')),
    path('api/', include('api.urls')),
    path('', custom_login),  # Default to login page
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Custom admin site headers
admin.site.site_header = "SysUnit Bot Admin"
admin.site.site_title = "SysUnit Bot Admin Portal"
admin.site.index_title = "Welcome to SysUnit Bot Administration"