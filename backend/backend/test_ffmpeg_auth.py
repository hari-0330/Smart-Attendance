#!/usr/bin/env python3
"""
Test FFmpeg with different authentication methods
"""
import subprocess

def test_ffmpeg_methods():
    """Test different FFmpeg connection methods"""
    
    camera_ip = "10.218.116.108"
    username = "harikrishnan"
    password = "harikrishnan"
    
    # Different URL formats to try
    urls = [
        f"rtsp://{username}:{password}@{camera_ip}/stream1",
        f"rtsp://{username}:{password}@{camera_ip}:554/stream1",
        f"rtsp://{camera_ip}/stream1",  # Auth via headers
        f"rtsp://{camera_ip}:554/stream1",
    ]
    
    for i, url in enumerate(urls, 1):
        print(f"\n{'='*60}")
        print(f"Test {i}: {url}")
        print('='*60)
        
        # Build command
        if username not in url:
            # Try with separate auth
            cmd = [
                'ffmpeg',
                '-rtsp_transport', 'tcp',
                '-user', username,
                '-password', password,
                '-i', url,
                '-vframes', '1',
                '-f', 'null',
                '-'
            ]
        else:
            cmd = [
                'ffmpeg',
                '-rtsp_transport', 'tcp',
                '-i', url,
                '-vframes', '1',
                '-f', 'null',
                '-'
            ]
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=10
            )
            
            # Check for success indicators
            if "Stream #0" in result.stderr or result.returncode == 0:
                print("✅ SUCCESS! This URL format works!")
                print("\nStream info:")
                for line in result.stderr.split('\n'):
                    if 'Stream #' in line or 'Video:' in line:
                        print(f"   {line.strip()}")
                
                # Try to capture actual frame
                print("\n📷 Capturing test frame...")
                cmd_frame = cmd[:-3] + ['-y', 'test_frame.jpg']
                result2 = subprocess.run(cmd_frame, capture_output=True, timeout=10)
                
                if result2.returncode == 0:
                    print("✅ Frame saved to test_frame.jpg")
                    return url
                    
            else:
                print("❌ Failed")
                # Show last few lines of error
                error_lines = [l for l in result.stderr.split('\n') if l.strip()][-3:]
                for line in error_lines:
                    print(f"   {line}")
                    
        except subprocess.TimeoutExpired:
            print("❌ Timeout")
        except Exception as e:
            print(f"❌ Error: {e}")
    
    print("\n" + "="*60)
    print("❌ All methods failed")
    return None

if __name__ == "__main__":
    print("Testing different FFmpeg connection methods...")
    print("This will help identify the correct URL format.\n")
    
    working_url = test_ffmpeg_methods()
    
    if working_url:
        print(f"\n🎉 Working URL: {working_url}")
        print("\nUse this URL in your application!")
    else:
        print("\n💡 FFmpeg cannot connect with any method.")
        print("This might be a camera-specific issue.")
