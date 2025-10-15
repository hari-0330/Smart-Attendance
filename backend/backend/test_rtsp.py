#!/usr/bin/env python3
"""
Test script for RTSP stream connection
This script tests the connection to the Tapo C320WS camera
"""

import cv2
import sys
import time

def test_rtsp_connection(rtsp_url):
    """Test RTSP connection and capture a few frames"""
    print(f"Testing RTSP connection to: {rtsp_url}")
    
    try:
        # Create VideoCapture object
        cap = cv2.VideoCapture(rtsp_url)
        
        if not cap.isOpened():
            print("❌ Error: Could not open RTSP stream")
            return False
        
        print("✅ RTSP stream opened successfully")
        
        # Set buffer size to reduce latency
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        
        # Try to read a few frames
        frame_count = 0
        max_frames = 5
        
        print("📹 Attempting to capture frames...")
        
        while frame_count < max_frames:
            ret, frame = cap.read()
            
            if ret:
                frame_count += 1
                height, width = frame.shape[:2]
                print(f"✅ Frame {frame_count}: {width}x{height} pixels")
                
                # Save first frame as test image
                if frame_count == 1:
                    cv2.imwrite('test_frame.jpg', frame)
                    print("💾 Saved test frame as 'test_frame.jpg'")
            else:
                print(f"❌ Failed to read frame {frame_count + 1}")
                break
            
            time.sleep(0.5)  # Small delay between frames
        
        # Release the capture
        cap.release()
        
        if frame_count > 0:
            print(f"✅ Successfully captured {frame_count} frames")
            return True
        else:
            print("❌ No frames captured")
            return False
            
    except Exception as e:
        print(f"❌ Error during RTSP test: {e}")
        return False

def main():
    # Default Tapo C320WS RTSP URL
    default_url = "rtsp://harikrishnan:harikrishnan@10.120.242.108/stream1"
    
    # Use provided URL or default
    rtsp_url = sys.argv[1] if len(sys.argv) > 1 else default_url
    
    print("🔍 RTSP Connection Test")
    print("=" * 50)
    
    success = test_rtsp_connection(rtsp_url)
    
    print("=" * 50)
    if success:
        print("🎉 RTSP connection test PASSED")
        print("✅ Camera is accessible and streaming")
        print("✅ You can now use the RTSP attendance feature")
    else:
        print("❌ RTSP connection test FAILED")
        print("🔧 Troubleshooting tips:")
        print("   • Check camera power and network connection")
        print("   • Verify RTSP URL and credentials")
        print("   • Ensure camera is on the same network")
        print("   • Check firewall settings")
        print("   • Try accessing camera web interface first")
    
    return 0 if success else 1

if __name__ == "__main__":
    exit(main())

