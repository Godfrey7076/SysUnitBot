#!/usr/bin/env python
"""
Check if project is properly setup
"""

import os
import sys
import django

def check_file_exists(path, description):
    """Check if a file exists"""
    if os.path.exists(path):
        print(f"✅ {description}: {path}")
        return True
    else:
        print(f"❌ {description}: MISSING at {path}")
        return False

def main():
    print("\n🔍 PROJECT STATUS CHECK")
    print("="*60)
    
    # Check essential files
    essential_files = [
        ('manage.py', 'Django management script'),
        ('sysunit_core/settings.py', 'Django settings'),
        ('security/models.py', 'Security models'),
        ('security/views.py', 'Security views'),
        ('security/urls.py', 'Security URLs'),
        ('dashboard/views.py', 'Dashboard views'),
        ('requirements.txt', 'Python requirements'),
    ]
    
    all_good = True
    for file_path, description in essential_files:
        if not check_file_exists(file_path, description):
            all_good = False
    
    # Check directories
    print("\n📁 Checking directories:")
    directories = ['static', 'media', 'templates', 'templates/security', 'templates/admin']
    for directory in directories:
        if os.path.exists(directory):
            print(f"✅ Directory: {directory}/")
        else:
            print(f"❌ Missing directory: {directory}/")
            all_good = False
    
    # Try to setup Django
    print("\n⚙️  Django setup check:")
    try:
        sys.path.append(os.path.dirname(os.path.abspath(__file__)))
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sysunit_core.settings')
        django.setup()
        print("✅ Django setup successful")
        
        # Check database models
        from security.models import CustomUser
        user_count = CustomUser.objects.count()
        print(f"✅ Database accessible, users found: {user_count}")
        
    except Exception as e:
        print(f"❌ Django setup failed: {e}")
        all_good = False
    
    print("\n" + "="*60)
    if all_good:
        print("🎉 ALL CHECKS PASSED! Project is ready.")
        print("\nRun: python manage.py runserver")
        print("Then visit: http://localhost:8000/")
    else:
        print("⚠️  SOME ISSUES FOUND. Please fix them above.")
        print("\nRun: python setup_project.py to fix issues")
    print("="*60)

if __name__ == '__main__':
    main()