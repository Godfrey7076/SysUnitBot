from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, LoginLog, SecurityEvent

@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ('email', 'first_name', 'last_name', 'access_level', 'is_staff', 'is_active')
    list_filter = ('access_level', 'is_staff', 'is_active', 'is_locked')
    search_fields = ('email', 'first_name', 'last_name', 'employee_id')
    ordering = ('email',)
    
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal info', {'fields': ('first_name', 'last_name', 'phone_number', 'department')}),
        ('Staff info', {'fields': ('employee_id', 'job_title', 'hire_date', 'access_level', 'security_clearance')}),
        ('Permissions', {'fields': ('can_access_pentest', 'can_access_security_logs', 'can_manage_users', 'is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Security', {'fields': ('two_factor_enabled', 'last_login_ip', 'login_attempts', 'is_locked', 'lockout_time')}),
        ('Important dates', {'fields': ('last_login', 'date_joined', 'last_security_training')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'password1', 'password2', 'first_name', 'last_name', 'access_level'),
        }),
    )

@admin.register(LoginLog)
class LoginLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'login_time', 'ip_address', 'success', 'failure_reason')
    list_filter = ('success', 'login_time')
    search_fields = ('user__email', 'ip_address')
    readonly_fields = ('login_time',)
    date_hierarchy = 'login_time'

@admin.register(SecurityEvent)
class SecurityEventAdmin(admin.ModelAdmin):
    list_display = ('event_type', 'severity', 'user', 'timestamp', 'resolved')
    list_filter = ('event_type', 'severity', 'resolved', 'timestamp')
    search_fields = ('description', 'user__email', 'ip_address')
    readonly_fields = ('timestamp',)
    date_hierarchy = 'timestamp'
    actions = ['mark_as_resolved']
    
    def mark_as_resolved(self, request, queryset):
        updated = queryset.update(resolved=True, resolved_by=request.user, resolved_at=timezone.now())
        self.message_user(request, f'{updated} events marked as resolved.')
    mark_as_resolved.short_description = "Mark selected events as resolved"