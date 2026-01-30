#!/usr/bin/env python
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sysunit_core.settings')
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    django.setup()
    from django.urls import reverse, resolve, NoReverseMatch
    
    print("Testing URL configurations...")
    print("="*60)
    
    urls_to_test = [
        ('admin:index', [], 'Admin index'),
        ('login', [], 'Login page'),
        ('logout', [], 'Logout'),
        ('dashboard:index', [], 'Dashboard'),
        ('security:staff_login', [], 'Staff login'),
        ('security:events', [], 'Security events'),
        ('api:metrics', [], 'API metrics'),
    ]
    
    for url_name, args, description in urls_to_test:
        try:
            url = reverse(url_name, args=args)
            print(f"✓ {description}: {url_name} -> {url}")
        except NoReverseMatch as e:
            print(f"✗ {description}: {url_name} - ERROR: {e}")
    
    print("="*60)
    print("URL test complete!")
    
except Exception as e:
    print(f"Error: {e}")