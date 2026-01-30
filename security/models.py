from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils import timezone
import urllib.parse

class CustomUserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('The Email field must be set')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(email, password, **extra_fields)

class CustomUser(AbstractUser):
    username = None
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=20, blank=True)
    department = models.CharField(max_length=100, blank=True)
    
    profile_image = models.CharField(
        max_length=500, 
        blank=True, 
        default='',
        help_text='Avatar URL or path'
    )
    
    two_factor_enabled = models.BooleanField(default=False)
    last_login_ip = models.GenericIPAddressField(blank=True, null=True)
    login_attempts = models.IntegerField(default=0)
    is_locked = models.BooleanField(default=False)
    lockout_time = models.DateTimeField(blank=True, null=True)
    
    # Staff-specific fields
    employee_id = models.CharField(max_length=50, blank=True, unique=True, null=True)
    job_title = models.CharField(max_length=100, blank=True)
    hire_date = models.DateField(blank=True, null=True)
    access_level = models.CharField(
        max_length=20,
        choices=[
            ('BASIC', 'Basic Access'),
            ('STAFF', 'Staff Access'),
            ('MANAGER', 'Manager Access'),
            ('ADMIN', 'Admin Access'),
        ],
        default='BASIC'
    )
    security_clearance = models.CharField(
        max_length=20,
        choices=[
            ('NONE', 'No Clearance'),
            ('CONFIDENTIAL', 'Confidential'),
            ('SECRET', 'Secret'),
            ('TOP_SECRET', 'Top Secret'),
        ],
        default='NONE'
    )
    last_security_training = models.DateField(blank=True, null=True)
    can_access_pentest = models.BooleanField(default=False)
    can_access_security_logs = models.BooleanField(default=False)
    can_manage_users = models.BooleanField(default=False)
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []
    
    objects = CustomUserManager()
    
    def __str__(self):
        return self.email
    
    @property
    def is_staff_member(self):
        """Check if user is a staff member"""
        return self.is_staff or self.access_level in ['STAFF', 'MANAGER', 'ADMIN']
    
    @property
    def access_permissions(self):
        """Get user's permissions as a list"""
        permissions = []
        if self.can_access_pentest:
            permissions.append('PENETRATION_TESTING')
        if self.can_access_security_logs:
            permissions.append('SECURITY_LOGS')
        if self.can_manage_users:
            permissions.append('USER_MANAGEMENT')
        return permissions
    
    @property
    def avatar_url(self):
        """Get avatar URL - generates one if not set"""
        if self.profile_image:
            return self.profile_image
        
        # Generate default avatar using UI Avatars
        name = self.get_full_name() or self.email.split('@')[0]
        # URL encode the name
        encoded_name = urllib.parse.quote(name)
        return f'https://ui-avatars.com/api/?name={encoded_name}&background=3498db&color=fff&size=128'
    
    @property
    def display_name(self):
        """Get display name (full name or email)"""
        full_name = self.get_full_name()
        if full_name:
            return full_name
        return self.email
    
    @property
    def role(self):
        """Get user role description"""
        if self.is_superuser:
            return 'Super Administrator'
        return dict(self._meta.get_field('access_level').choices).get(self.access_level, 'Unknown')
    
    @property
    def status(self):
        """Get user status"""
        if self.is_locked:
            return 'Locked'
        if not self.is_active:
            return 'Inactive'
        return 'Active'
    
    def reset_login_attempts(self):
        """Reset login attempts"""
        self.login_attempts = 0
        self.is_locked = False
        self.lockout_time = None
        self.save()
    
    def increment_login_attempts(self):
        """Increment login attempts and lock if needed"""
        self.login_attempts += 1
        if self.login_attempts >= 3:
            self.is_locked = True
            self.lockout_time = timezone.now()
        self.save()

class LoginLog(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, null=True, blank=True)
    login_time = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField()
    success = models.BooleanField(default=True)
    failure_reason = models.CharField(max_length=200, blank=True)
    
    class Meta:
        ordering = ['-login_time']
        verbose_name = 'Login Log'
        verbose_name_plural = 'Login Logs'
    
    def __str__(self):
        status = "Success" if self.success else "Failed"
        return f"{self.user.email if self.user else 'Unknown'} - {status} - {self.login_time.strftime('%Y-%m-%d %H:%M')}"

class SecurityEvent(models.Model):
    EVENT_TYPES = [
        ('LOGIN_SUCCESS', 'Login Success'),
        ('LOGIN_FAILED', 'Login Failed'),
        ('USER_LOCKED', 'User Locked'),
        ('USER_UNLOCKED', 'User Unlocked'),
        ('PASSWORD_CHANGED', 'Password Changed'),
        ('PROFILE_UPDATED', 'Profile Updated'),
        ('SYSTEM_ALERT', 'System Alert'),
        ('PENETRATION_DETECTED', 'Penetration Detected'),
        ('USER_CREATED', 'User Created'),
        ('USER_DELETED', 'User Deleted'),
        ('PERMISSION_CHANGED', 'Permission Changed'),
        ('SECURITY_SCAN', 'Security Scan'),
        ('THREAT_DETECTED', 'Threat Detected'),
    ]
    
    SEVERITY_LEVELS = [
        ('INFO', 'Info'),
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
        ('CRITICAL', 'Critical'),
    ]
    
    event_type = models.CharField(max_length=50, choices=EVENT_TYPES)
    severity = models.CharField(max_length=20, choices=SEVERITY_LEVELS)
    description = models.TextField()
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    user = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    resolved = models.BooleanField(default=False)
    resolved_by = models.ForeignKey(
        CustomUser, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='resolved_events'
    )
    resolved_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-timestamp']
        verbose_name = 'Security Event'
        verbose_name_plural = 'Security Events'
        indexes = [
            models.Index(fields=['timestamp']),
            models.Index(fields=['event_type']),
            models.Index(fields=['severity']),
            models.Index(fields=['resolved']),
        ]
    
    def __str__(self):
        return f"{self.get_event_type_display()} - {self.timestamp.strftime('%Y-%m-%d %H:%M')}"
    
    def mark_as_resolved(self, resolved_by_user):
        """Mark event as resolved"""
        self.resolved = True
        self.resolved_by = resolved_by_user
        self.resolved_at = timezone.now()
        self.save()
    
    @property
    def duration(self):
        """Get event duration if resolved"""
        if self.resolved and self.resolved_at:
            return self.resolved_at - self.timestamp
        return None
    
    @classmethod
    def create_event(cls, event_type, severity, description, user=None, ip_address=None):
        """Helper method to create security events"""
        return cls.objects.create(
            event_type=event_type,
            severity=severity,
            description=description,
            user=user,
            ip_address=ip_address
        )

# Helper functions for common security operations
def create_login_event(user, ip_address, success, failure_reason=''):
    """Create login event log"""
    LoginLog.objects.create(
        user=user,
        ip_address=ip_address,
        success=success,
        failure_reason=failure_reason
    )
    
    # Also create security event for failed logins
    if not success:
        SecurityEvent.create_event(
            event_type='LOGIN_FAILED',
            severity='HIGH' if user and user.login_attempts >= 2 else 'MEDIUM',
            description=f'Failed login attempt for {user.email if user else "unknown user"} from {ip_address}. Reason: {failure_reason}',
            user=user,
            ip_address=ip_address
        )
    else:
        SecurityEvent.create_event(
            event_type='LOGIN_SUCCESS',
            severity='INFO',
            description=f'Successful login for {user.email} from {ip_address}',
            user=user,
            ip_address=ip_address
        )

def create_security_alert(event_type, description, severity='MEDIUM', user=None, ip_address=None):
    """Create security alert/event"""
    return SecurityEvent.create_event(
        event_type=event_type,
        severity=severity,
        description=description,
        user=user,
        ip_address=ip_address
    )

def get_user_security_summary(user):
    """Get security summary for a user"""
    from django.db.models import Count, Q
    from datetime import datetime, timedelta
    
    thirty_days_ago = datetime.now() - timedelta(days=30)
    
    summary = {
        'total_logins': LoginLog.objects.filter(user=user).count(),
        'failed_logins': LoginLog.objects.filter(user=user, success=False).count(),
        'recent_logins': LoginLog.objects.filter(user=user, login_time__gte=thirty_days_ago).count(),
        'security_events': SecurityEvent.objects.filter(user=user).count(),
        'unresolved_events': SecurityEvent.objects.filter(user=user, resolved=False).count(),
        'last_login': LoginLog.objects.filter(user=user, success=True).order_by('-login_time').first(),
        'login_locations': LoginLog.objects.filter(user=user).values('ip_address').annotate(
            count=Count('id')
        ).order_by('-count')[:5]
    }
    
    return summary