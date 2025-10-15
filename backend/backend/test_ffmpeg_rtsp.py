#!/usr/bin/env python3
"""
Test FFmpeg RTSP connection directly
"""
import subprocess
import sys

def test_ffmpeg_rtsp(rtsp_url):
    """Test if FFmpeg can connect to RTSP stream"""
    print("=" * 60)
    print("Testing FFmpeg RTSP Connection")
    print("=" * 60)
    print(f"\nRTSP URL: {rtsp_url}\n")
    
    # Test 1: Get stream info
    print("Test 1: Getting stream information...")
    cmd = [
        'ffmpeg',
        '-rtsp_transport', 'tcp',
        '-i', rtsp_url,
        '-t', '1',
        '-f', 'null',
        '-'
    ]
    
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=15
        )
        
        if "Stream #0" in result.stderr:
            print("✅ FFmpeg can connect to the stream!")
            print("\nStream info:")
            for line in result.stderr.split('\n'):
                if 'Stream #' in line or 'Video:' in line or 'Audio:' in line:
                    print(f"   {line.strip()}")
            
            # Test 2: Capture a frame
            print("\n\nTest 2: Capturing a test frame...")
            cmd_frame = [
                'ffmpeg',
                '-rtsp_transport', 'tcp',
                '-i', rtsp_url,
                '-vframes', '1',
                '-y',
                'ffmpeg_test_frame.jpg'
            ]
            
            result2 = subprocess.run(
                cmd_frame,
                capture_output=True,
                text=True,
                timeout=15
            )
            
            if result2.returncode == 0:
                print("✅ Frame captured successfully!")
                print("   Saved to: ffmpeg_test_frame.jpg")
                return True
            else:
                print("❌ Failed to capture frame")
                print(f"   Error: {result2.stderr[-500:]}")
                return False
        else:
            print("❌ FFmpeg cannot connect to stream")
            print(f"\nError output:\n{result.stderr[-1000:]}")
            return False
            
    except subprocess.TimeoutExpired:
        print("❌ Connection timeout (15 seconds)")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    # Default URL
    rtsp_url = "rtsp://harikrishnan:harikrishnan@10.218.116.108/stream1"
    
    if len(sys.argv) > 1:
        rtsp_url = sys.argv[1]
    
    print(f"Testing with URL: {rtsp_url}")
    print("(You can pass a different URL as argument)\n")
    
    success = test_ffmpeg_rtsp(rtsp_url)
    
    if success:
        print("\n🎉 FFmpeg RTSP connection works!")
        print("The issue might be with OpenCV's FFmpeg integration.")
    else:
        print("\n❌ FFmpeg cannot connect to this RTSP stream")
        print("\n💡 Possible issues:")
        print("   1. Wrong IP address")
        print("   2. Camera not accessible from this network")
        print("   3. Firewall blocking connection")
        print("   4. Wrong credentials")
