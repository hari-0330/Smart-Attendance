#!/usr/bin/env python3
"""
HTTP Snapshot Capture for IP Cameras
Alternative to RTSP when OpenCV/VLC don't work
"""

import requests
import cv2
import numpy as np
from requests.auth import HTTPBasicAuth
import time

class HTTPSnapshotCapture:
    """Capture frames from IP camera using HTTP snapshot endpoint"""
    
    def __init__(self, camera_ip, username, password, snapshot_path="/cgi-bin/snapshot.cgi"):
        self.camera_ip = camera_ip
        self.username = username
        self.password = password
        self.snapshot_path = snapshot_path
        self.is_connected = False
        
        # Common snapshot URLs for different camera brands
        self.snapshot_urls = [
            f"http://{camera_ip}{snapshot_path}",
            f"http://{camera_ip}/snapshot.jpg",
            f"http://{camera_ip}/cgi-bin/snapshot.cgi",
            f"http://{camera_ip}/image/jpeg.cgi",
            f"http://{camera_ip}/jpg/image.jpg",
            f"http://{camera_ip}/snap.jpg",
        ]
        
    def connect(self):
        """Test connection to camera"""
        print(f"🔌 Testing HTTP snapshot connection to {self.camera_ip}")
        
        for url in self.snapshot_urls:
            try:
                print(f"   Trying: {url}")
                response = requests.get(
                    url,
                    auth=HTTPBasicAuth(self.username, self.password),
                    timeout=5
                )
                
                if response.status_code == 200 and len(response.content) > 1000:
                    # Try to decode as image
                    img_array = np.frombuffer(response.content, dtype=np.uint8)
                    img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
                    
                    if img is not None:
                        print(f"   ✅ Connected successfully!")
                        self.snapshot_url = url
                        self.is_connected = True
                        return True
            except Exception as e:
                print(f"   ❌ Failed: {e}")
                continue
        
        print("❌ Could not connect to camera via HTTP")
        return False
    
    def capture_frame(self):
        """Capture a single frame"""
        if not self.is_connected:
            return None
        
        try:
            response = requests.get(
                self.snapshot_url,
                auth=HTTPBasicAuth(self.username, self.password),
                timeout=5
            )
            
            if response.status_code == 200:
                img_array = np.frombuffer(response.content, dtype=np.uint8)
                img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
                return img
            
            return None
            
        except Exception as e:
            print(f"❌ Frame capture error: {e}")
            return None
    
    def release(self):
        """Release resources"""
        self.is_connected = False
        print("🔌 HTTP snapshot connection released")


def test_http_snapshot(camera_ip, username, password):
    """Test HTTP snapshot capture"""
    print("=" * 60)
    print("Testing HTTP Snapshot Capture")
    print("=" * 60)
    
    capture = HTTPSnapshotCapture(camera_ip, username, password)
    
    if capture.connect():
        print("\n📷 Capturing test frame...")
        frame = capture.capture_frame()
        
        if frame is not None:
            print(f"✅ Frame captured! Size: {frame.shape}")
            
            # Save test image
            test_path = "http_test_frame.jpg"
            cv2.imwrite(test_path, frame)
            print(f"💾 Saved test frame to: {test_path}")
            
            capture.release()
            return True
        else:
            print("❌ Failed to capture frame")
            return False
    else:
        print("❌ Failed to connect")
        return False


if __name__ == "__main__":
    # Test with Tapo camera
    camera_ip = "10.218.116.108"
    username = "harikrishnan"
    password = "harikrishnan"
    
    import sys
    if len(sys.argv) > 1:
        camera_ip = sys.argv[1]
    if len(sys.argv) > 2:
        username = sys.argv[2]
    if len(sys.argv) > 3:
        password = sys.argv[3]
    
    success = test_http_snapshot(camera_ip, username, password)
    
    if success:
        print("\n🎉 HTTP snapshot capture is working!")
    else:
        print("\n❌ HTTP snapshot capture failed")
        print("\n💡 Note: Not all cameras support HTTP snapshots.")
        print("   You may need to install VLC or FFmpeg for RTSP support.")
