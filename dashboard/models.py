from django.db import models
from django.conf import settings
from django.utils import timezone

class Alert(models.Model):
    PRIORITY_CHOICES = [
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
        ('CRITICAL', 'Critical'),
    ]
    
    TYPE_CHOICES = [
        ('SECURITY', 'Security'),
        ('SYSTEM', 'System'),
        ('NETWORK', 'Network'),
        ('PERFORMANCE', 'Performance'),
    ]
    
    title = models.CharField(max_length=200)
    description = models.TextField()
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='MEDIUM')
    alert_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='SYSTEM')
    triggered_at = models.DateTimeField(auto_now_add=True)
    is_resolved = models.BooleanField(default=False)
    resolved_at = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.title} ({self.priority})"
    
    class Meta:
        ordering = ['-triggered_at']

class DashboardConfig(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    refresh_interval = models.IntegerField(default=30)  # seconds
    show_cpu = models.BooleanField(default=True)
    show_memory = models.BooleanField(default=True)
    show_disk = models.BooleanField(default=True)
    show_network = models.BooleanField(default=True)
    
    def __str__(self):
        return f"Dashboard config for {self.user.email}"

class SystemMetrics(models.Model):
    cpu_usage = models.FloatField()
    memory_usage = models.FloatField()
    disk_usage = models.FloatField()
    network_in = models.FloatField()  # MB
    network_out = models.FloatField()  # MB
    active_connections = models.IntegerField()
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-timestamp']
        verbose_name_plural = "System metrics"
    
    def __str__(self):
        return f"Metrics at {self.timestamp.strftime('%H:%M:%S')}"

class Notification(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Notification for {self.user.email}"