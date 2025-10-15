#!/usr/bin/env python3
"""
Test OpenCV with direct stream access
"""
import cv2
import os
import time

def test_opencv_methods():
    """Test different OpenCV capture methods"""
    
    rtsp_url = "rtsp://harikrishnan:harikrishnan@10.218.116.108/stream1"
    
    print("=" * 60)
    print("Testing OpenCV Direct Methods")
    print("=" * 60)
    
    # Set environment variables for FFmpeg
    os.environ['OPENCV_FFMPEG_CAPTURE_OPTIONS'] = 'rtsp_transport;tcp|stimeout;5000000'
    os.environ['OPENCV_FFMPEG_READ_ATTEMPTS'] = '10'
    
    methods = [
        ("CAP_FFMPEG with TCP", cv2.CAP_FFMPEG, {
            cv2.CAP_PROP_OPEN_TIMEOUT_MSEC: 30000,
            cv2.CAP_PROP_READ_TIMEOUT_MSEC: 30000,
            cv2.CAP_PROP_BUFFERSIZE: 1,
        }),
        ("CAP_ANY", cv2.CAP_ANY, {
            cv2.CAP_PROP_BUFFERSIZE: 1,
        }),
        ("CAP_GSTREAMER", cv2.CAP_GSTREAMER, {
            cv2.CAP_PROP_BUFFERSIZE: 1,
        }),
    ]
    
    for name, backend, props in methods:
        print(f"\n{name}:")
        print("-" * 40)
        
        try:
            print(f"   Opening stream...")
            cap = cv2.VideoCapture(rtsp_url, backend)
            
            # Set properties
            for prop, value in props.items():
                cap.set(prop, value)
            
            if cap.isOpened():
                print(f"   ✅ Stream opened")
                
                # Try to read multiple frames
                print(f"   Reading frames...")
                for i in range(10):
                    ret, frame = cap.read()
                    if ret and frame is not None and frame.size > 0:
                        print(f"   ✅ Frame {i+1} captured! Size: {frame.shape}")
                        cv2.imwrite(f'opencv_test_{name.replace(" ", "_")}.jpg', frame)
                        cap.release()
                        return True
                    print(f"   ⏳ Attempt {i+1}/10...")
                    time.sleep(1)
                
                print(f"   ❌ Could not read frames")
                cap.release()
            else:
                print(f"   ❌ Failed to open stream")
                cap.release()
                
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    return False

if __name__ == "__main__":
    print("Testing OpenCV with your camera...")
    print(f"FFmpeg available: {cv2.getBuildInformation().find('FFMPEG') > 0}\n")
    
    success = test_opencv_methods()
    
    if success:
        print("\n🎉 OpenCV capture works!")
    else:
        print("\n❌ All OpenCV methods failed")
        print("\n💡 Your TP-Link camera appears to have restrictions that")
        print("   prevent automated frame capture via standard methods.")
        print("\n📝 Possible solutions:")
        print("   1. Check camera settings for RTSP restrictions")
        print("   2. Update camera firmware")
        print("   3. Use camera's mobile app API (if available)")
        print("   4. Use manual webcam capture instead of RTSP")
