#!/usr/bin/env python3
"""
Test different OpenCV backends for RTSP
"""

import cv2

def test_rtsp_backends(rtsp_url):
    """Test RTSP with different OpenCV backends"""
    backends = [
        (cv2.CAP_FFMPEG, "FFmpeg"),
        (cv2.CAP_GSTREAMER, "GStreamer"),
        (cv2.CAP_DSHOW, "DirectShow"),
        (cv2.CAP_ANY, "Any Available")
    ]
    
    print(f"Testing RTSP backends for: {rtsp_url}")
    print("=" * 60)
    
    for backend_id, backend_name in backends:
        print(f"\n🔍 Testing {backend_name} backend...")
        
        try:
            cap = cv2.VideoCapture(rtsp_url, backend_id)
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            cap.set(cv2.CAP_PROP_FPS, 10)
            
            if cap.isOpened():
                ret, frame = cap.read()
                if ret and frame is not None:
                    height, width = frame.shape[:2]
                    print(f"✅ {backend_name}: SUCCESS - {width}x{height}")
                    cap.release()
                    return backend_id, backend_name
                else:
                    print(f"❌ {backend_name}: Opened but no frame")
            else:
                print(f"❌ {backend_name}: Failed to open")
            
            cap.release()
            
        except Exception as e:
            print(f"❌ {backend_name}: Error - {e}")
    
    return None, None

def main():
    rtsp_url = "rtsp://harikrishnan:harikrishnan@10.120.242.108/stream1"
    
    backend_id, backend_name = test_rtsp_backends(rtsp_url)
    
    print("\n" + "=" * 60)
    if backend_id is not None:
        print(f"🎉 SUCCESS: {backend_name} backend works!")
        print(f"Backend ID: {backend_id}")
        print("You can use this backend in your application")
    else:
        print("❌ No working backend found")
        print("💡 Try installing FFmpeg or GStreamer")
    
    return 0 if backend_id is not None else 1

if __name__ == "__main__":
    exit(main())



