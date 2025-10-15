#!/usr/bin/env python3
"""
Simple RTSP connection test
This script tests if OpenCV can connect to the RTSP stream
"""

import cv2
import sys

def test_rtsp_opencv(rtsp_url):
    """Test RTSP connection with OpenCV"""
    print(f"Testing OpenCV connection to: {rtsp_url}")
    
    try:
        # Create VideoCapture object
        cap = cv2.VideoCapture(rtsp_url)
        
        # Configure for RTSP
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        cap.set(cv2.CAP_PROP_FPS, 10)
        
        if not cap.isOpened():
            print("❌ Error: Could not open RTSP stream with OpenCV")
            return False
        
        print("✅ RTSP stream opened with OpenCV")
        
        # Try to read a few frames
        frame_count = 0
        max_frames = 3
        
        print("📹 Attempting to capture frames with OpenCV...")
        
        while frame_count < max_frames:
            ret, frame = cap.read()
            
            if ret and frame is not None:
                frame_count += 1
                height, width = frame.shape[:2]
                print(f"✅ Frame {frame_count}: {width}x{height} pixels")
                
                # Save first frame as test image
                if frame_count == 1:
                    cv2.imwrite('opencv_test_frame.jpg', frame)
                    print("💾 Saved test frame as 'opencv_test_frame.jpg'")
            else:
                print(f"❌ Failed to read frame {frame_count + 1}")
                break
            
            # Small delay between frames
            import time
            time.sleep(0.5)
        
        # Release the capture
        cap.release()
        
        if frame_count > 0:
            print(f"✅ Successfully captured {frame_count} frames with OpenCV")
            return True
        else:
            print("❌ No frames captured with OpenCV")
            return False
            
    except Exception as e:
        print(f"❌ Error during OpenCV RTSP test: {e}")
        return False

def main():
    # Your RTSP URL
    rtsp_url = "rtsp://harikrishnan:harikrishnan@10.120.242.108/stream1"
    
    print("🔍 OpenCV RTSP Connection Test")
    print("=" * 50)
    
    success = test_rtsp_opencv(rtsp_url)
    
    print("=" * 50)
    if success:
        print("🎉 OpenCV RTSP connection test PASSED")
        print("✅ OpenCV can access your camera stream")
        print("✅ The backend should work with your camera")
    else:
        print("❌ OpenCV RTSP connection test FAILED")
        print("🔧 This might be why the backend can't connect")
        print("💡 Try these solutions:")
        print("   • Install opencv-python: pip install opencv-python")
        print("   • Check if OpenCV supports RTSP on your system")
        print("   • Try different OpenCV backends")
    
    return 0 if success else 1

if __name__ == "__main__":
    exit(main())

