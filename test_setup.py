#!/usr/bin/env python3
"""
Setup verification script for Cirro Invitation Agent.
Run this to verify your installation and configuration.
"""

import sys
import os

def check_python_version():
    """Check if Python version is 3.7+"""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 7:
        print("✓ Python version: {}.{}.{} (OK)".format(
            version.major, version.minor, version.micro
        ))
        return True
    else:
        print("✗ Python version: {}.{}.{} (Need 3.7+)".format(
            version.major, version.minor, version.micro
        ))
        return False

def check_dependencies():
    """Check if required packages are installed"""
    required = [
        'google.auth',
        'google_auth_oauthlib',
        'googleapiclient',
        'dotenv'
    ]
    
    missing = []
    for package in required:
        try:
            __import__(package)
            print(f"✓ Package '{package}' installed")
        except ImportError:
            print(f"✗ Package '{package}' missing")
            missing.append(package)
    
    if missing:
        print("\nInstall missing packages with:")
        print("  pip install -r requirements.txt")
        return False
    return True

def check_files():
    """Check if required files exist"""
    files = {
        'requirements.txt': 'Required',
        'config.py': 'Required',
        'auth.py': 'Required',
        'gmail_monitor.py': 'Required',
        'calendar_handler.py': 'Required',
        'agent.py': 'Required',
        '.env.example': 'Optional',
        'credentials.json': 'Required (you must provide)',
    }
    
    all_good = True
    for filename, status in files.items():
        exists = os.path.exists(filename)
        if exists:
            print(f"✓ {filename} found")
        else:
            if 'Optional' in status:
                print(f"⚠ {filename} not found ({status})")
            else:
                print(f"✗ {filename} not found ({status})")
                if filename == 'credentials.json':
                    all_good = False
    
    return all_good

def check_config():
    """Check configuration"""
    try:
        import config
        print(f"✓ Configuration loaded")
        print(f"  - Cirro patterns: {', '.join(config.CIRRO_SENDER_PATTERNS)}")
        print(f"  - Check interval: {config.CHECK_INTERVAL}s")
        print(f"  - Log level: {config.LOG_LEVEL}")
        return True
    except Exception as e:
        print(f"✗ Configuration error: {e}")
        return False

def main():
    """Run all checks"""
    print("=" * 60)
    print("Cirro Invitation Agent - Setup Verification")
    print("=" * 60)
    print()
    
    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("Project Files", check_files),
        ("Configuration", check_config),
    ]
    
    results = []
    for name, check_func in checks:
        print(f"\n[{name}]")
        results.append(check_func())
    
    print("\n" + "=" * 60)
    if all(results):
        print("✓ All checks passed! You're ready to run the agent.")
        print("\nNext steps:")
        print("  1. Run: python agent.py")
        print("  2. Complete OAuth authentication in browser")
        print("  3. Agent will start processing invitations")
    else:
        print("✗ Some checks failed. Please fix the issues above.")
        print("\nSee README.md for detailed setup instructions.")
    print("=" * 60)
    
    return 0 if all(results) else 1

if __name__ == '__main__':
    sys.exit(main())
