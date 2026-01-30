from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django.contrib.auth.decorators import user_passes_test
from .models import SecurityEvent, LoginLog, CustomUser
from dashboard.models import Alert
import json

def custom_login(request):
    """Custom login view with cyberpunk design"""
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        ip_address = get_client_ip(request)
        user_agent = request.META.get('HTTP_USER_AGENT', '')
        
        # Check if user exists
        try:
            user = CustomUser.objects.get(email=email)
            
            # Check if account is locked
            if user.is_locked:
                if user.lockout_time and (timezone.now() - user.lockout_time).seconds < 300:  # 5 minutes lock
                    messages.error(request, 'Account is locked. Try again in 5 minutes.')
                    log_login_attempt(user, ip_address, user_agent, False, 'Account locked')
                    return render(request, 'security/login.html')
                else:
                    # Unlock after 5 minutes
                    user.is_locked = False
                    user.login_attempts = 0
                    user.lockout_time = None
                    user.save()
            
            # Authenticate user
            user_auth = authenticate(request, email=email, password=password)
            
            if user_auth is not None:
                # Successful login
                login(request, user_auth)
                
                # Update user info
                user.last_login_ip = ip_address
                user.login_attempts = 0
                user.save()
                
                # Log successful login
                log_login_attempt(user, ip_address, user_agent, True)
                create_security_event('LOGIN_SUCCESS', 'LOW', f'User {email} logged in from {ip_address}', user)
                
                return redirect('dashboard:index')
            else:
                # Failed login
                user.login_attempts += 1
                
                # Lock account after 3 failed attempts
                if user.login_attempts >= 3:
                    user.is_locked = True
                    user.lockout_time = timezone.now()
                    messages.error(request, 'Account locked due to too many failed attempts.')
                    create_security_event('USER_LOCKED', 'HIGH', f'User {email} locked due to failed attempts', user)
                    
                    # Create alert
                    Alert.objects.create(
                        title='Account Locked',
                        description=f'User {email} account locked due to multiple failed login attempts from {ip_address}',
                        priority='HIGH',
                        alert_type='SECURITY'
                    )
                
                user.save()
                messages.error(request, 'Invalid email or password.')
                log_login_attempt(user, ip_address, user_agent, False, 'Invalid credentials')
                create_security_event('LOGIN_FAILED', 'MEDIUM', f'Failed login attempt for {email} from {ip_address}')
                
        except CustomUser.DoesNotExist:
            messages.error(request, 'Invalid email or password.')
            log_login_attempt(None, ip_address, user_agent, False, 'User not found')
            create_security_event('LOGIN_FAILED', 'MEDIUM', f'Failed login attempt for non-existent user {email}')
        
        return render(request, 'security/login.html')
    
    # GET request - show login page
    if request.user.is_authenticated:
        return redirect('dashboard:index')
    
    return render(request, 'security/login.html')

def custom_logout(request):
    """Custom logout view"""
    if request.user.is_authenticated:
        create_security_event('LOGIN_SUCCESS', 'LOW', f'User {request.user.email} logged out', request.user)
    
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('login')

def staff_login(request):
    """Staff-specific login portal"""
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        remember = request.POST.get('remember')
        ip_address = get_client_ip(request)
        user_agent = request.META.get('HTTP_USER_AGENT', '')
        
        try:
            user = CustomUser.objects.get(email=email)
            
            # Check if user is staff
            if not user.is_staff and user.access_level == 'BASIC':
                messages.error(request, 'Access denied. Staff members only.')
                log_login_attempt(user, ip_address, user_agent, False, 'Not a staff member')
                return render(request, 'security/staff_login.html')
            
            # Check if account is locked
            if user.is_locked:
                messages.error(request, 'Account is locked. Contact administrator.')
                return render(request, 'security/staff_login.html')
            
            # Authenticate
            user_auth = authenticate(request, email=email, password=password)
            
            if user_auth is not None:
                login(request, user_auth)
                
                # Set session length based on remember me
                if remember:
                    request.session.set_expiry(2592000)  # 30 days
                else:
                    request.session.set_expiry(86400)  # 1 day
                
                # Update user info
                user.last_login_ip = ip_address
                user.login_attempts = 0
                user.save()
                
                # Log successful login
                log_login_attempt(user, ip_address, user_agent, True)
                create_security_event('LOGIN_SUCCESS', 'LOW', f'Staff {email} logged in from {ip_address}', user)
                
                # Redirect based on permissions
                if user.is_superuser:
                    return redirect('/admin/')
                else:
                    return redirect('staff_dashboard')
            
            else:
                # Failed login
                user.login_attempts += 1
                
                if user.login_attempts >= 3:
                    user.is_locked = True
                    user.lockout_time = timezone.now()
                    user.save()
                    messages.error(request, 'Account locked due to too many failed attempts.')
                    create_security_event('USER_LOCKED', 'HIGH', f'Staff {email} locked', user)
                else:
                    messages.error(request, 'Invalid credentials.')
                    log_login_attempt(user, ip_address, user_agent, False, 'Invalid password')
                    create_security_event('LOGIN_FAILED', 'MEDIUM', f'Failed staff login for {email}')
                
                user.save()
                
        except CustomUser.DoesNotExist:
            messages.error(request, 'Invalid credentials.')
            log_login_attempt(None, ip_address, user_agent, False, 'User not found')
        
        return render(request, 'security/staff_login.html')
    
    # GET request - show login page
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect('staff_dashboard')
        else:
            return redirect('dashboard:index')
    
    return render(request, 'security/staff_login.html')

@login_required
def staff_dashboard(request):
    """Staff-specific dashboard"""
    if not request.user.is_staff:
        messages.error(request, 'Access denied. Staff members only.')
        return redirect('dashboard:index')
    
    # Get staff-specific data
    context = {
        'user': request.user,
        'permissions': request.user.access_permissions,
        'recent_alerts': Alert.objects.filter(
            alert_type__in=['SYSTEM', 'PERFORMANCE']
        ).order_by('-triggered_at')[:5] if hasattr(request.user, 'access_permissions') else [],
        'my_events': SecurityEvent.objects.filter(
            user=request.user
        ).order_by('-timestamp')[:10],
    }
    
    return render(request, 'security/staff_dashboard.html', context)

def is_admin(user):
    """Check if user is admin"""
    return user.is_superuser or (hasattr(user, 'access_level') and user.access_level == 'ADMIN')

@login_required
@user_passes_test(is_admin)
def staff_registration(request):
    """Register new staff members (admin only)"""
    if request.method == 'POST':
        email = request.POST.get('email')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        department = request.POST.get('department')
        job_title = request.POST.get('job_title')
        access_level = request.POST.get('access_level')
        
        # Generate random password
        import secrets
        import string
        alphabet = string.ascii_letters + string.digits
        password = ''.join(secrets.choice(alphabet) for _ in range(12))
        
        try:
            # Create staff user
            user = CustomUser.objects.create_user(
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name,
                department=department,
                job_title=job_title,
                access_level=access_level,
                is_staff=True,
                is_active=True
            )
            
            # Set permissions based on access level
            if access_level in ['MANAGER', 'ADMIN']:
                user.can_access_pentest = True
                user.can_access_security_logs = True
                user.can_manage_users = access_level == 'ADMIN'
                user.save()
            
            # Log the event
            create_security_event(
                'USER_CREATED', 
                'LOW', 
                f'Staff member {email} registered by {request.user.email}',
                request.user
            )
            
            # Send email with credentials (in production, use email)
            messages.success(
                request, 
                f'Staff member {email} registered. Temporary password: {password}'
            )
            
            return redirect('staff_management')
            
        except Exception as e:
            messages.error(request, f'Error creating staff member: {str(e)}')
    
    return render(request, 'security/staff_register.html')

@login_required
@user_passes_test(is_admin)
def staff_management(request):
    """Manage staff members (admin only)"""
    staff_members = CustomUser.objects.filter(is_staff=True).order_by('-date_joined')
    
    if request.method == 'POST':
        action = request.POST.get('action')
        user_id = request.POST.get('user_id')
        
        try:
            user = CustomUser.objects.get(id=user_id)
            
            if action == 'deactivate':
                user.is_active = False
                user.save()
                messages.success(request, f'User {user.email} deactivated.')
                
            elif action == 'activate':
                user.is_active = True
                user.save()
                messages.success(request, f'User {user.email} activated.')
                
            elif action == 'reset_password':
                import secrets
                import string
                alphabet = string.ascii_letters + string.digits
                new_password = ''.join(secrets.choice(alphabet) for _ in range(12))
                user.set_password(new_password)
                user.save()
                messages.success(request, f'Password reset for {user.email}. New password: {new_password}')
                
            elif action == 'update_permissions':
                user.can_access_pentest = 'pentest' in request.POST.getlist('permissions')
                user.can_access_security_logs = 'logs' in request.POST.getlist('permissions')
                user.can_manage_users = 'manage_users' in request.POST.getlist('permissions')
                user.save()
                messages.success(request, f'Permissions updated for {user.email}.')
            
        except CustomUser.DoesNotExist:
            messages.error(request, 'User not found.')
    
    context = {
        'staff_members': staff_members,
        'total_staff': staff_members.count(),
        'active_staff': staff_members.filter(is_active=True).count(),
    }
    
    return render(request, 'security/staff_management.html', context)

@login_required
def security_events(request):
    """View security events"""
    events = SecurityEvent.objects.all().order_by('-timestamp')[:50]
    return render(request, 'security/events.html', {'events': events})

@login_required
def login_logs(request):
    """View login logs"""
    logs = LoginLog.objects.all().order_by('-login_time')[:50]
    return render(request, 'security/logs.html', {'logs': logs})

@csrf_exempt
def api_login(request):
    """API endpoint for login (for frontend)"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            email = data.get('email')
            password = data.get('password')
            
            user = authenticate(request, email=email, password=password)
            
            if user is not None:
                login(request, user)
                return JsonResponse({
                    'success': True,
                    'message': 'Login successful',
                    'user': {
                        'email': user.email,
                        'name': user.get_full_name() or user.email
                    }
                })
            else:
                return JsonResponse({
                    'success': False,
                    'error': 'Invalid credentials'
                }, status=401)
                
        except json.JSONDecodeError:
            return JsonResponse({
                'success': False,
                'error': 'Invalid JSON'
            }, status=400)
    
    return JsonResponse({
        'success': False,
        'error': 'Method not allowed'
    }, status=405)

# Helper functions
def get_client_ip(request):
    """Get client IP address"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip

def log_login_attempt(user, ip_address, user_agent, success, failure_reason=''):
    """Log login attempt"""
    LoginLog.objects.create(
        user=user,
        ip_address=ip_address,
        user_agent=user_agent,
        success=success,
        failure_reason=failure_reason
    )

def create_security_event(event_type, severity, description, user=None, ip_address=None):
    """Create security event"""
    SecurityEvent.objects.create(
        event_type=event_type,
        severity=severity,
        description=description,
        user=user,
        ip_address=ip_address
    )