#!/usr/bin/env python3
"""
Check if all requirements are installed and services are running
"""

import subprocess
import sys
import requests
import json

def check_python_packages():
    """Check if required Python packages are installed"""
    print("🔍 Checking Python packages...")
    
    required_packages = [
        'fastapi', 'uvicorn', 'pymongo', 'face_recognition', 
        'opencv-python', 'python-multipart', 'twilio', 'python-dotenv'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} - NOT INSTALLED")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n📦 Install missing packages with:")
        print(f"pip install {' '.join(missing_packages)}")
        return False
    
    print("✅ All Python packages are installed!")
    return True

def check_mongodb():
    """Check if MongoDB is running"""
    print("\n🔍 Checking MongoDB...")
    
    try:
        from pymongo import MongoClient
        client = MongoClient("mongodb://localhost:27017/")
        client.admin.command('ping')
        print("✅ MongoDB is running!")
        return True
    except Exception as e:
        print(f"❌ MongoDB is not running: {e}")
        print("💡 Start MongoDB service or install MongoDB")
        return False

def check_backend():
    """Check if backend server is running"""
    print("\n🔍 Checking Backend Server...")
    
    try:
        response = requests.get("http://localhost:8000/test", timeout=5)
        if response.status_code == 200:
            print("✅ Backend server is running!")
            return True
    except Exception as e:
        print(f"❌ Backend server is not running: {e}")
        print("💡 Start backend with: cd backend && python -m uvicorn app:app --reload")
        return False

def check_frontend():
    """Check if frontend server is running"""
    print("\n🔍 Checking Frontend Server...")
    
    try:
        response = requests.get("http://localhost:5173", timeout=5)
        if response.status_code == 200:
            print("✅ Frontend server is running!")
            return True
    except Exception as e:
        print(f"❌ Frontend server is not running: {e}")
        print("💡 Start frontend with: cd frontend && npm run dev")
        return False

def main():
    """Main check function"""
    print("🧪 Smart Attendance System - Requirements Check")
    print("=" * 60)
    
    checks = [
        ("Python Packages", check_python_packages),
        ("MongoDB", check_mongodb),
        ("Backend Server", check_backend),
        ("Frontend Server", check_frontend),
    ]
    
    results = []
    for check_name, check_func in checks:
        try:
            success = check_func()
            results.append((check_name, success))
        except Exception as e:
            print(f"❌ Error checking {check_name}: {e}")
            results.append((check_name, False))
    
    print("\n" + "=" * 60)
    print("📊 Check Results Summary:")
    print("=" * 60)
    
    for check_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} - {check_name}")
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    print(f"\nOverall: {passed}/{total} checks passed")
    
    if passed == total:
        print("🎉 All systems are ready! You can use the application.")
    else:
        print("⚠️  Some issues found. Please fix them before using the application.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

