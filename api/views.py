from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from datetime import datetime, timedelta
import json

# Import from correct modules
from dashboard.models import SystemMetrics, Alert
from security.models import SecurityEvent
from pentest.models import PenetrationTest, Vulnerability

@csrf_exempt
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
        })

@csrf_exempt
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
            }
            for alert in alerts
        ]
        
        return JsonResponse({'alerts': data})
        
    except Exception as e:
        print(f"Error in api_alerts: {e}")
        return JsonResponse({'alerts': []})

@csrf_exempt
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

@csrf_exempt
@login_required
def api_vulnerabilities(request):
    """API endpoint for vulnerabilities"""
    try:
        vulnerabilities = Vulnerability.objects.all().order_by('-discovered_at')[:20]
        
        data = [
            {
                'id': vuln.id,
                'name': vuln.name,
                'severity': vuln.severity,
                'description': vuln.description,
                'cve_id': vuln.cve_id,
                'affected_component': vuln.affected_component,
                'discovered_at': vuln.discovered_at.strftime('%Y-%m-%d %H:%M'),
                'is_fixed': vuln.is_fixed,
            }
            for vuln in vulnerabilities
        ]
        
        return JsonResponse({'vulnerabilities': data})
        
    except Exception as e:
        print(f"Error in api_vulnerabilities: {e}")
        return JsonResponse({'vulnerabilities': []})

@csrf_exempt
@login_required
def api_pentest_tests(request):
    """API endpoint for penetration tests"""
    try:
        tests = PenetrationTest.objects.all().order_by('-start_time')[:10]
        
        data = [
            {
                'id': test.id,
                'name': test.name,
                'test_type': test.test_type,
                'target': test.target,
                'status': test.status,
                'start_time': test.start_time.strftime('%Y-%m-%d %H:%M'),
                'vulnerabilities_found': test.vulnerabilities_found,
                'severity_score': test.severity_score,
            }
            for test in tests
        ]
        
        return JsonResponse({'tests': data})
        
    except Exception as e:
        print(f"Error in api_pentest_tests: {e}")
        return JsonResponse({'tests': []})

@csrf_exempt
def health_check(request):
    """Health check endpoint"""
    return JsonResponse({
        'status': 'ok',
        'timestamp': datetime.now().isoformat(),
        'version': '2.0.1'
    })