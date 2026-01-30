from django.contrib import admin
from .models import Alert, DashboardConfig, SystemMetrics, Notification

@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    list_display = ('title', 'priority', 'alert_type', 'triggered_at', 'is_resolved')
    list_filter = ('priority', 'alert_type', 'is_resolved')
    search_fields = ('title', 'description')
    readonly_fields = ('triggered_at',)
    actions = ['mark_as_resolved']
    
    def mark_as_resolved(self, request, queryset):
        queryset.update(is_resolved=True)
    mark_as_resolved.short_description = "Mark selected alerts as resolved"

@admin.register(SystemMetrics)
class SystemMetricsAdmin(admin.ModelAdmin):
    list_display = ('timestamp', 'cpu_usage', 'memory_usage', 'disk_usage', 'active_connections')
    list_filter = ('timestamp',)
    readonly_fields = ('timestamp',)
    date_hierarchy = 'timestamp'

@admin.register(DashboardConfig)
class DashboardConfigAdmin(admin.ModelAdmin):
    list_display = ('user', 'refresh_interval')
    search_fields = ('user__email',)

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'message', 'is_read', 'created_at')
    list_filter = ('is_read', 'created_at')
    search_fields = ('user__email', 'message')
    actions = ['mark_as_read']
    
    def mark_as_read(self, request, queryset):
        queryset.update(is_read=True)
    mark_as_read.short_description = "Mark selected notifications as read"