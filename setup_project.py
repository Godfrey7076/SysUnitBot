#!/usr/bin/env python
"""
Complete project setup script
"""

import os
import sys
import subprocess
import time

def run_command(cmd, description):
    """Run a shell command with description"""
    print(f"\n{'='*60}")
    print(f"📋 {description}")
    print(f"{'='*60}")
    print(f"$ {cmd}")
    
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Success")
            if result.stdout:
                print(result.stdout)
        else:
            print("❌ Failed")
            if result.stderr:
                print(f"Error: {result.stderr}")
        return result.returncode == 0
    except Exception as e:
        print(f"❌ Exception: {e}")
        return False

def main():
    print("\n" + "="*60)
    print("    SYSUNIT BOT PROJECT SETUP")
    print("="*60)
    
    # Check Python version
    print(f"\n🐍 Python Version: {sys.version}")
    
    # Step 1: Install requirements
    print("\n📦 Installing requirements...")
    if not run_command("pip install -r requirements.txt", "Installing Python packages"):
        print("⚠️  Some packages failed to install, trying to continue...")
    
    # Step 2: Create necessary directories
    print("\n📁 Creating directories...")
    directories = ['static', 'media', 'templates/security', 'templates/admin', 'templates/pentest', 'templates/registration']
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"  Created: {directory}")
    
    # Step 3: Run migrations
    if not run_command("python manage.py makemigrations", "Creating migrations"):
        print("⚠️  Migration creation failed, trying to continue...")
    
    if not run_command("python manage.py migrate", "Applying migrations"):
        print("❌ Migration failed. Check for errors above.")
        return
    
    # Step 4: Create users
    if not run_command("python create_users_simple.py", "Creating test users"):
        print("⚠️  User creation had issues, but continuing...")
    
    # Step 5: Collect static files
    run_command("python manage.py collectstatic --noinput", "Collecting static files")
    
    # Step 6: Create test data
    print("\n📊 Creating test data...")
    try:
        import django
        django.setup()
        
        # Check if dashboard app exists
        try:
            from dashboard.models import Alert
            
            # Create some test alerts
            test_alerts = [
                ('System Secure', 'All systems operating normally', 'LOW', 'SYSTEM'),
                ('CPU Usage High', 'CPU usage at 85% for 10 minutes', 'HIGH', 'PERFORMANCE'),
                ('Failed Logins', 'Multiple failed login attempts detected', 'MEDIUM', 'SECURITY'),
                ('Database Backup', 'Scheduled backup completed successfully', 'LOW', 'SYSTEM'),
            ]
            
            for title, desc, priority, alert_type in test_alerts:
                Alert.objects.get_or_create(
                    title=title,
                    defaults={
                        'description': desc,
                        'priority': priority,
                        'alert_type': alert_type
                    }
                )
            print("✅ Test alerts created")
        except ImportError:
            print("⚠️  Dashboard app not available, skipping test alerts")
            
    except Exception as e:
        print(f"⚠️  Could not create test data: {e}")
    
    # Final message
    print("\n" + "="*60)
    print("    🎉 SETUP COMPLETE!")
    print("="*60)
    print("\n🚀 Ready to launch! Run:")
    print("   python manage.py runserver")
    print("\n🌐 Then open in your browser:")
    print("   • http://localhost:8000/")
    print("   • http://localhost:8000/security/staff-login/")
    print("   • http://localhost:8000/admin/")
    print("\n🔑 Test Credentials:")
    print("   Admin: admin@sysunit.com / admin123")
    print("   Staff: staff@sysunit.com / staff123")
    print("   User:  user@sysunit.com / user123")
    print("   Manager: manager@sysunit.com / manager123")
    print("="*60)

if __name__ == '__main__':
    main()