from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from datetime import datetime, timedelta
import psutil
import os
import platform
from .models import Alert, SystemMetrics, Notification
from pentest.models import PenetrationTest, Vulnerability
from security.models import SecurityEvent

@login_required
def dashboard(request):
    """Main dashboard view"""
    # Get recent alerts
    recent_alerts = Alert.objects.filter(is_resolved=False).order_by('-triggered_at')[:5]
    
    # Get active penetration tests
    try:
        active_tests = PenetrationTest.objects.filter(status='RUNNING')[:5]
    except Exception as e:
        print(f"Error getting active tests: {e}")
        active_tests = []
    
    # Get security events
    try:
        recent_events = SecurityEvent.objects.all().order_by('-timestamp')[:10]
    except Exception as e:
        print(f"Error getting security events: {e}")
        recent_events = []
    
    # Get system metrics
    system_metrics = get_system_metrics()
    
    # Get vulnerability stats
    try:
        vuln_stats = {
            'critical': Vulnerability.objects.filter(severity='CRITICAL').count(),
            'high': Vulnerability.objects.filter(severity='HIGH').count(),
            'medium': Vulnerability.objects.filter(severity='MEDIUM').count(),
            'low': Vulnerability.objects.filter(severity='LOW').count(),
        }
    except Exception as e:
        print(f"Error getting vulnerability stats: {e}")
        vuln_stats = {'critical': 0, 'high': 0, 'medium': 0, 'low': 0}
    
    context = {
        'user': request.user,
        'recent_alerts': recent_alerts,
        'active_tests': active_tests,
        'recent_events': recent_events,
        'system_metrics': system_metrics,
        'vuln_stats': vuln_stats,
    }
    
    return render(request, 'dashboard/index.html', context)

def get_system_metrics():
    """Get current system metrics"""
    try:
        # Get system metrics using psutil
        cpu_percent = psutil.cpu_percent(interval=0.5)
        memory = psutil.virtual_memory()
        
        # Get disk usage
        try:
            disk = psutil.disk_usage('/')
            disk_percent = disk.percent
        except:
            disk_percent = 0.0
        
        # Get network stats
        try:
            net_io = psutil.net_io_counters()
            network_in = net_io.bytes_recv / 1024 / 1024  # MB
            network_out = net_io.bytes_sent / 1024 / 1024  # MB
        except:
            network_in = 0.0
            network_out = 0.0
        
        # Get active connections
        try:
            connections = len(psutil.net_connections())
        except:
            connections = 0
        
        # Save to database
        metrics = SystemMetrics.objects.create(
            cpu_usage=cpu_percent,
            memory_usage=memory.percent,
            disk_usage=disk_percent,
            network_in=network_in,
            network_out=network_out,
            active_connections=connections
        )
        
        return {
            'cpu': round(cpu_percent, 1),
            'memory': round(memory.percent, 1),
            'disk': round(disk_percent, 1),
            'network_in': round(network_in, 2),
            'network_out': round(network_out, 2),
            'connections': connections,
            'timestamp': datetime.now().strftime('%H:%M:%S')
        }
        
    except Exception as e:
        print(f"Error getting system metrics: {e}")
        # Return mock data if psutil fails
        current_time = datetime.now()
        return {
            'cpu': 5.3,
            'memory': 62.4,
            'disk': 37.9,
            'network_in': 12.5,
            'network_out': 8.2,
            'connections': 24,
            'timestamp': current_time.strftime('%H:%M:%S')
        }

@login_required
def api_metrics(request):
    """API endpoint for system metrics"""
    try:
        hours = int(request.GET.get('hours', 1))
        since = datetime.now() - timedelta(hours=hours)
        
        metrics = SystemMetrics.objects.filter(timestamp__gte=since).order_by('timestamp')[:100]
        
        data = {
            'timestamps': [m.timestamp.strftime('%H:%M') for m in metrics],
            'cpu': [m.cpu_usage for m in metrics],
            'memory': [m.memory_usage for m in metrics],
            'disk': [m.disk_usage for m in metrics],
            'network_in': [m.network_in for m in metrics],
            'network_out': [m.network_out for m in metrics],
            'connections': [m.active_connections for m in metrics],
            'current': get_system_metrics()
        }
        
        return JsonResponse(data)
        
    except Exception as e:
        print(f"Error in api_metrics: {e}")
        return JsonResponse({
            'timestamps': [],
            'cpu': [],
            'memory': [],
            'disk': [],
            'network_in': [],
            'network_out': [],
            'connections': [],
            'current': get_system_metrics()
        })

@login_required
def api_alerts(request):
    """API endpoint for alerts"""
    try:
        alerts = Alert.objects.filter(is_resolved=False).order_by('-triggered_at')[:10]
        
        data = [
            {
                'id': alert.id,
                'title': alert.title,
                'description': alert.description,
                'priority': alert.priority,
                'type': alert.alert_type,
                'time': alert.triggered_at.strftime('%H:%M:%S'),
                'is_resolved': alert.is_resolved
            }
            for alert in alerts
        ]
        
        return JsonResponse({'alerts': data})
        
    except Exception as e:
        print(f"Error in api_alerts: {e}")
        return JsonResponse({'alerts': []})

@login_required
def api_security_events(request):
    """API endpoint for security events"""
    try:
        events = SecurityEvent.objects.all().order_by('-timestamp')[:20]
        
        data = [
            {
                'id': event.id,
                'event_type': event.event_type,
                'severity': event.severity,
                'description': event.description,
                'timestamp': event.timestamp.strftime('%H:%M:%S'),
                'resolved': event.resolved,
                'user': event.user.email if event.user else 'System'
            }
            for event in events
        ]
        
        return JsonResponse({'events': data})
        
    except Exception as e:
        print(f"Error in api_security_events: {e}")
        return JsonResponse({'events': []})

def create_test_data():
    """Create test data for development"""
    from django.contrib.auth import get_user_model
    User = get_user_model()
    
    # Create test alerts
    test_alerts = [
        {
            'title': 'High CPU Usage Detected',
            'description': 'CPU usage exceeded 80% threshold for 5 minutes',
            'priority': 'HIGH',
            'alert_type': 'PERFORMANCE'
        },
        {
            'title': 'Multiple Failed Login Attempts',
            'description': '3 failed login attempts detected from IP 192.168.1.100',
            'priority': 'MEDIUM',
            'alert_type': 'SECURITY'
        },
        {
            'title': 'Database Connection Slow',
            'description': 'Database response time increased by 200%',
            'priority': 'MEDIUM',
            'alert_type': 'SYSTEM'
        },
    ]
    
    for alert_data in test_alerts:
        if not Alert.objects.filter(title=alert_data['title']).exists():
            Alert.objects.create(**alert_data)
    
    print("Test data created successfully")