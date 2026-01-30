#!/usr/bin/env python
"""
Project Status & Git Upload Script for SysUnit Bot
Shows what has been completed and helps upload to GitHub
"""

import os
import sys
import json
import subprocess
from datetime import datetime
from pathlib import Path

class ProjectStatus:
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.status_file = self.project_root / 'project_status.json'
        self.git_username = "godfrey7076"
        self.repo_name = "SysUnitBot"
        
    def check_project_structure(self):
        """Check what files and folders exist"""
        print("\n" + "="*60)
        print("📁 PROJECT STRUCTURE CHECK")
        print("="*60)
        
        structure = {
            'Core Files': [
                ('manage.py', 'Django management script'),
                ('requirements.txt', 'Python dependencies'),
                ('setup_project.py', 'Project setup script'),
                ('create_users.py', 'User creation script'),
                ('check_project.py', 'Project health check'),
            ],
            'Django Apps': [
                ('sysunit_core/', 'Main Django project'),
                ('security/', 'Security app with authentication'),
                ('dashboard/', 'Dashboard app with monitoring'),
                ('pentest/', 'Penetration testing app'),
                ('api/', 'API endpoints'),
            ],
            'Templates': [
                ('templates/', 'HTML templates'),
                ('templates/security/', 'Security templates'),
                ('templates/dashboard/', 'Dashboard templates'),
                ('templates/admin/', 'Admin templates'),
            ],
            'Static Files': [
                ('static/', 'Static assets'),
                ('staticfiles/', 'Collected static files'),
            ],
            'Database': [
                ('db.sqlite3', 'SQLite database'),
            ]
        }
        
        all_good = True
        for category, files in structure.items():
            print(f"\n{category}:")
            for file_path, description in files:
                path = self.project_root / file_path
                if path.exists():
                    if path.is_dir():
                        print(f"  ✅ {file_path}/ - {description}")
                    else:
                        size = path.stat().st_size
                        print(f"  ✅ {file_path} ({size:,} bytes) - {description}")
                else:
                    print(f"  ❌ {file_path} - MISSING - {description}")
                    all_good = False
        
        return all_good
    
    def check_django_setup(self):
        """Check Django configuration"""
        print("\n" + "="*60)
        print("⚙️  DJANGO SETUP CHECK")
        print("="*60)
        
        try:
            # Try to import Django
            import django
            from django.conf import settings
            
            os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sysunit_core.settings')
            django.setup()
            
            print("✅ Django setup successful")
            
            # Check models
            from security.models import CustomUser
            user_count = CustomUser.objects.count()
            print(f"✅ Database accessible - Users: {user_count}")
            
            # Check admin user
            try:
                admin = CustomUser.objects.get(email='admin@sysunit.com')
                print(f"✅ Admin user exists: {admin.email}")
            except:
                print("⚠️  Admin user not found - Run create_users.py")
            
            return True
        except Exception as e:
            print(f"❌ Django setup failed: {e}")
            return False
    
    def check_requirements(self):
        """Check installed packages"""
        print("\n" + "="*60)
        print("📦 INSTALLED PACKAGES")
        print("="*60)
        
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'pip', 'list', '--format=json'],
                capture_output=True, text=True
            )
            
            if result.returncode == 0:
                packages = json.loads(result.stdout)
                required_packages = [
                    'Django', 'djangorestframework', 'psutil', 
                    'cryptography', 'Pillow', 'requests'
                ]
                
                installed_packages = {pkg['name'].lower(): pkg for pkg in packages}
                
                for req in required_packages:
                    if req.lower() in installed_packages:
                        version = installed_packages[req.lower()]['version']
                        print(f"✅ {req} {version}")
                    else:
                        print(f"❌ {req} - NOT INSTALLED")
                
                print(f"\n📊 Total packages installed: {len(packages)}")
                return True
            else:
                print(f"❌ Failed to get package list: {result.stderr}")
                return False
                
        except Exception as e:
            print(f"❌ Error checking packages: {e}")
            return False
    
    def get_project_stats(self):
        """Get project statistics"""
        print("\n" + "="*60)
        print("📊 PROJECT STATISTICS")
        print("="*60)
        
        stats = {
            'python_files': 0,
            'html_files': 0,
            'css_files': 0,
            'js_files': 0,
            'total_files': 0,
            'total_size': 0,
        }
        
        for root, dirs, files in os.walk(self.project_root):
            # Skip virtual environment and git folders
            if 'venv' in root or '.git' in root or '__pycache__' in root:
                continue
                
            for file in files:
                file_path = Path(root) / file
                stats['total_files'] += 1
                stats['total_size'] += file_path.stat().st_size
                
                if file.endswith('.py'):
                    stats['python_files'] += 1
                elif file.endswith('.html'):
                    stats['html_files'] += 1
                elif file.endswith('.css'):
                    stats['css_files'] += 1
                elif file.endswith('.js'):
                    stats['js_files'] += 1
        
        print(f"📄 Python files: {stats['python_files']}")
        print(f"🌐 HTML files: {stats['html_files']}")
        print(f"🎨 CSS files: {stats['css_files']}")
        print(f"⚡ JavaScript files: {stats['js_files']}")
        print(f"📦 Total files: {stats['total_files']}")
        print(f"💾 Total size: {stats['total_size']:,} bytes ({stats['total_size']/1024/1024:.2f} MB)")
        
        return stats
    
    def save_status_report(self):
        """Save current project status to file"""
        status = {
            'timestamp': datetime.now().isoformat(),
            'project_name': 'SysUnit Bot Security System',
            'version': '2.0.1',
            'features_completed': [
                'Custom User Model with Staff/Access Levels',
                'Authentication System (Login/Logout)',
                'Staff Dashboard with Permissions',
                'Security Events Logging',
                'System Monitoring Dashboard',
                'Penetration Testing Models',
                'API Endpoints',
                'Cyberpunk UI Templates',
                'Admin Interface Customization',
                'Project Setup Scripts',
            ],
            'features_in_progress': [
                'Real-time WebSocket Updates',
                'Penetration Testing Tools Implementation',
                'Advanced Security Scanning',
                'Report Generation',
                'Email Notifications',
            ],
            'next_steps': [
                'Implement penetration testing tools',
                'Add real-time notifications',
                'Create vulnerability reports',
                'Add multi-factor authentication',
                'Implement API rate limiting',
            ],
            'urls_available': [
                'http://localhost:8000/ - Main Login',
                'http://localhost:8000/dashboard/ - User Dashboard',
                'http://localhost:8000/staff-login/ - Staff Login',
                'http://localhost:8000/staff-dashboard/ - Staff Dashboard',
                'http://localhost:8000/admin/ - Admin Panel',
                'http://localhost:8000/security/events/ - Security Events',
                'http://localhost:8000/api/metrics/ - API Metrics',
            ],
            'test_credentials': {
                'admin': 'admin@sysunit.com / admin123',
                'staff': 'staff@sysunit.com / staff123',
                'user': 'user@sysunit.com / user123',
                'manager': 'manager@sysunit.com / manager123',
            },
            'technology_stack': [
                'Django 4.2.16',
                'Python 3.11/3.12',
                'SQLite (Development)',
                'Tailwind CSS',
                'Font Awesome',
                'REST Framework',
                'WebSocket (Channels)',
                'Redis (for WebSocket)',
            ]
        }
        
        with open(self.status_file, 'w') as f:
            json.dump(status, f, indent=2)
        
        print(f"\n📝 Status report saved to: {self.status_file}")
        return status
    
    def prepare_for_git(self):
        """Prepare project for GitHub upload"""
        print("\n" + "="*60)
        print("🐙 GITHUB PREPARATION")
        print("="*60)
        
        # Create .gitignore
        gitignore_content = """# Django
*.pyc
*__pycache__/*
db.sqlite3
db.sqlite3-journal

# Virtual Environment
venv/
env/
.venv/
ENV/

# Environment variables
.env
.env.local

# IDE
.vscode/
.idea/
*.swp
*.swo

# Static files collected
staticfiles/

# Media files
media/

# OS generated files
.DS_Store
.DS_Store?
._*
.Spotlight-V100
.Trashes
ehthumbs.db
Thumbs.db

# Logs
*.log

# Test coverage
.coverage
htmlcov/

# Distribution / packaging
dist/
build/
*.egg-info/

# PyInstaller
*.manifest
*.spec

# Installer logs
pip-log.txt
pip-delete-this-directory.txt

# Unit test / coverage reports
htmlcov/
.tox/
.coverage
.coverage.*
.cache
nosetests.xml
coverage.xml
*.cover
.hypothesis/
.pytest_cache/

# Translations
*.mo

# Django stuff:
*.log
local_settings.py

# Flask stuff:
instance/
.webassets-cache

# Scrapy stuff:
.scrapy

# Sphinx documentation
docs/_build/

# PyBuilder
target/

# Jupyter Notebook
.ipynb_checkpoints

# IPython
profile_default/
ipython_config.py

# pyenv
.python-version

# celery beat schedule file
celerybeat-schedule

# SageMath parsed files
*.sage.py

# dotenv
.env

# virtualenv
.venv
venv/

# Spyder project settings
.spyderproject
.spyproject

# Rope project settings
.ropeproject

# mkdocs documentation
/site

# mypy
.mypy_cache/
.dmypy.json
dmypy.json

# Pyre type checker
.pyre/

# pytype static type analyzer
.pytype/

# Cython debug symbols
cython_debug/

# Database backups
*.bak
"""
        
        gitignore_path = self.project_root / '.gitignore'
        with open(gitignore_path, 'w') as f:
            f.write(gitignore_content)
        print(f"✅ Created .gitignore")
        
        # Create README.md
        readme_content = f"""# SysUnit Bot - Security Monitoring & Penetration Testing System

![SysUnit Bot](https://img.shields.io/badge/Version-2.0.1-blue)
![Python](https://img.shields.io/badge/Python-3.11%2F3.12-green)
![Django](https://img.shields.io/badge/Django-4.2.16-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

## 🚀 Overview

SysUnit Bot is an advanced security monitoring and penetration testing platform built with Django. It provides real-time system monitoring, security event logging, staff management, and penetration testing capabilities.

## ✨ Features

### ✅ Completed
- Custom User Model with role-based access control
- Staff/Admin/Manager permission levels
- Cyberpunk-themed UI with Tailwind CSS
- Real-time system metrics monitoring
- Security events logging and tracking
- Login attempt monitoring and account locking
- Staff dashboard with permissions
- API endpoints for system data
- Automated project setup scripts

### 🚧 In Progress
- Penetration testing tools integration
- Real-time WebSocket notifications
- Advanced vulnerability scanning
- Report generation system

## 🛠️ Technology Stack

- **Backend**: Django 4.2.16, Python 3.11/3.12
- **Database**: SQLite (Development), PostgreSQL ready
- **Frontend**: HTML5, Tailwind CSS, JavaScript
- **APIs**: Django REST Framework
- **Real-time**: Django Channels, Redis
- **Authentication**: Custom JWT & Session-based
- **Security**: Cryptography, Rate Limiting

## 📁 Project Structure
