#!/usr/bin/env python3
"""
Test screenshot automation API
"""
import requests
import time

def test_screenshot_api():
    """Test the screenshot automation API"""
    
    base_url = "http://127.0.0.1:8000"
    
    print("=" * 60)
    print("Testing Screenshot Automation API")
    print("=" * 60)
    
    # Start automation
    print("\n1. Starting screenshot automation...")
    response = requests.post(f"{base_url}/screenshot/start")
    
    if response.status_code == 200:
        print("✅ Automation started!")
        print(f"   Response: {response.json()}")
    else:
        print(f"❌ Failed to start: {response.status_code}")
        print(f"   Error: {response.json()}")
        return
    
    # Check status
    print("\n2. Checking status...")
    response = requests.get(f"{base_url}/screenshot/status")
    
    if response.status_code == 200:
        status = response.json()
        print(f"✅ Status: {status}")
    else:
        print(f"❌ Failed to get status")
    
    # Wait and monitor
    print("\n3. Monitoring for 30 seconds...")
    print("   Make sure VLC is open and you're in front of camera!")
    print("   Check the backend console for detailed logs...")
    
    for i in range(6):
        time.sleep(5)
        print(f"   ... {(i+1)*5} seconds elapsed")
    
    # Stop automation
    print("\n4. Stopping automation...")
    response = requests.post(f"{base_url}/screenshot/stop")
    
    if response.status_code == 200:
        print("✅ Automation stopped!")
        print(f"   Response: {response.json()}")
    else:
        print(f"❌ Failed to stop")
    
    print("\n" + "=" * 60)
    print("Test complete! Check backend console for attendance logs.")
    print("=" * 60)

if __name__ == "__main__":
    print("📝 Instructions:")
    print("1. Make sure backend is running")
    print("2. Open VLC with camera stream")
    print("3. Stand in front of camera")
    print("4. Run this script\n")
    
    input("Press Enter to start test...")
    test_screenshot_api()
