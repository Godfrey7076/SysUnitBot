#!/usr/bin/env python
"""
Script to create test users for SysUnit Bot
"""

import os
import sys
import django

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sysunit_core.settings')
django.setup()

from security.models import CustomUser

def print_header(text):
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60)

def create_or_update_user(email, password, **kwargs):
    """Create or update a user with given credentials"""
    try:
        # Check if user exists
        user = CustomUser.objects.filter(email=email).first()
        
        if user:
            # Update existing user
            for key, value in kwargs.items():
                setattr(user, key, value)
            user.set_password(password)
            user.save()
            print(f"🔄 Updated user: {email}")
            return user, False
        else:
            # Create new user
            user = CustomUser.objects.create_user(
                email=email,
                password=password,
                **kwargs
            )
            print(f"✅ Created user: {email}")
            return user, True
            
    except Exception as e:
        print(f"❌ Error with user {email}: {e}")
        return None, False

def main():
    print_header("SYSUNIT BOT - USER SETUP")
    
    # Create Admin User
    admin, created = create_or_update_user(
        email='admin@sysunit.com',
        password='admin123',
        first_name='System',
        last_name='Administrator',
        department='IT Security',
        job_title='Security Administrator',
        access_level='ADMIN',
        is_staff=True,
        is_superuser=True,
        is_active=True,
        can_access_pentest=True,
        can_access_security_logs=True,
        can_manage_users=True,
        employee_id='ADMIN-001'
    )
    
    # Create Staff User
    staff, created = create_or_update_user(
        email='staff@sysunit.com',
        password='staff123',
        first_name='Security',
        last_name='Analyst',
        department='Security Operations',
        job_title='Security Analyst',
        access_level='STAFF',
        is_staff=True,
        is_active=True,
        can_access_pentest=False,
        can_access_security_logs=True,
        can_manage_users=False,
        employee_id='STAFF-001'
    )
    
    # Create Regular User
    user, created = create_or_update_user(
        email='user@sysunit.com',
        password='user123',
        first_name='Regular',
        last_name='User',
        department='General',
        job_title='User',
        access_level='BASIC',
        is_staff=False,
        is_active=True,
        can_access_pentest=False,
        can_access_security_logs=False,
        can_manage_users=False,
        employee_id='USER-001'
    )
    
    # Create Manager User
    manager, created = create_or_update_user(
        email='manager@sysunit.com',
        password='manager123',
        first_name='Security',
        last_name='Manager',
        department='Security Management',
        job_title='Security Manager',
        access_level='MANAGER',
        is_staff=True,
        is_active=True,
        can_access_pentest=True,
        can_access_security_logs=True,
        can_manage_users=True,
        employee_id='MGR-001'
    )
    
    print_header("USER CREDENTIALS")
    print("""
    ADMINISTRATOR
    Email:    admin@sysunit.com
    Password: admin123
    Access:   Full system access
    
    MANAGER
    Email:    manager@sysunit.com  
    Password: manager123
    Access:   Management access (pentest + logs + user management)
    
    STAFF
    Email:    staff@sysunit.com
    Password: staff123
    Access:   Staff access (security logs only)
    
    REGULAR USER
    Email:    user@sysunit.com
    Password: user123
    Access:   Basic dashboard access only
    """)
    
    print_header("ACCESS URLS")
    print("""
    🌐 Main Dashboard:      http://localhost:8000/dashboard/
    👥 Staff Login:         http://localhost:8000/security/staff-login/
    🔐 Regular Login:       http://localhost:8000/login/
    ⚙️  Admin Panel:        http://localhost:8000/admin/
    """)
    
    # Verify users were created
    print_header("VERIFICATION")
    total_users = CustomUser.objects.count()
    print(f"Total users in database: {total_users}")
    
    for u in CustomUser.objects.all():
        print(f"\n📧 {u.email}:")
        print(f"   Name: {u.get_full_name()}")
        print(f"   Role: {u.get_access_level_display()}")
        print(f"   Staff: {'✅' if u.is_staff else '❌'}")
        print(f"   Active: {'✅' if u.is_active else '❌'}")

if __name__ == '__main__':
    main()