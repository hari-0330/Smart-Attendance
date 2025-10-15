#!/usr/bin/env python3
"""
Test script for RTSP API endpoints
This script tests the RTSP connection API to ensure it works correctly
"""

import requests
import json

def test_rtsp_api():
    """Test RTSP API endpoints"""
    base_url = "http://localhost:8000"
    
    print("🔍 Testing RTSP API Endpoints")
    print("=" * 50)
    
    # Test data
    rtsp_url = "rtsp://harikrishnan:harikrishnan@10.120.242.108/stream1"
    stream_id = "test_camera"
    
    try:
        # Test 1: Connect to RTSP stream
        print("1. Testing RTSP Connect...")
        response = requests.post(f"{base_url}/rtsp/connect", data={
            "rtsp_url": rtsp_url,
            "stream_id": stream_id
        })
        
        if response.status_code == 200:
            print("✅ RTSP Connect: SUCCESS")
            print(f"   Response: {response.json()}")
        else:
            print(f"❌ RTSP Connect: FAILED ({response.status_code})")
            print(f"   Error: {response.text}")
            return False
        
        # Test 2: Check stream status
        print("\n2. Testing Stream Status...")
        response = requests.get(f"{base_url}/rtsp/status/{stream_id}")
        
        if response.status_code == 200:
            print("✅ Stream Status: SUCCESS")
            print(f"   Status: {response.json()}")
        else:
            print(f"❌ Stream Status: FAILED ({response.status_code})")
            print(f"   Error: {response.text}")
        
        # Test 3: Get latest frame
        print("\n3. Testing Frame Capture...")
        response = requests.get(f"{base_url}/rtsp/frame/{stream_id}")
        
        if response.status_code == 200:
            print("✅ Frame Capture: SUCCESS")
            data = response.json()
            print(f"   Frame size: {len(data.get('frame', ''))} characters")
            print(f"   Timestamp: {data.get('timestamp')}")
        else:
            print(f"❌ Frame Capture: FAILED ({response.status_code})")
            print(f"   Error: {response.text}")
        
        # Test 4: Mark attendance
        print("\n4. Testing Attendance Marking...")
        response = requests.post(f"{base_url}/rtsp/mark_attendance_batch", data={
            "stream_id": stream_id
        })
        
        if response.status_code == 200:
            print("✅ Attendance Marking: SUCCESS")
            print(f"   Response: {response.json()}")
        else:
            print(f"❌ Attendance Marking: FAILED ({response.status_code})")
            print(f"   Error: {response.text}")
        
        # Test 5: Disconnect
        print("\n5. Testing RTSP Disconnect...")
        response = requests.post(f"{base_url}/rtsp/disconnect", data={
            "stream_id": stream_id
        })
        
        if response.status_code == 200:
            print("✅ RTSP Disconnect: SUCCESS")
            print(f"   Response: {response.json()}")
        else:
            print(f"❌ RTSP Disconnect: FAILED ({response.status_code})")
            print(f"   Error: {response.text}")
        
        print("\n" + "=" * 50)
        print("🎉 RTSP API Test Completed!")
        return True
        
    except requests.exceptions.ConnectionError:
        print("❌ Error: Cannot connect to backend server")
        print("   Make sure the backend is running on http://localhost:8000")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    success = test_rtsp_api()
    exit(0 if success else 1)
