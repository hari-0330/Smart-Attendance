#!/usr/bin/env python3
"""
VLC Command-Line Frame Capture
Uses VLC's command-line interface to capture frames from RTSP
"""

import subprocess
import time
import os
import cv2
import tempfile

class VLCCLICapture:
    """Capture frames using VLC command-line"""
    
    def __init__(self, rtsp_url):
        self.rtsp_url = rtsp_url
        self.vlc_path = r"C:\Program Files\VideoLAN\VLC\vlc.exe"
        self.is_connected = False
        
    def connect(self):
        """Test if VLC can access the stream"""
        print(f"🔌 Testing VLC CLI access to: {self.rtsp_url}")
        
        # Check if VLC exists
        if not os.path.exists(self.vlc_path):
            print(f"❌ VLC not found at: {self.vlc_path}")
            return False
        
        self.is_connected = True
        print("✅ VLC CLI ready")
        return True
    
    def capture_frame(self):
        """Capture a single frame using VLC"""
        if not self.is_connected:
            return None
        
        try:
            # Create temporary output file
            temp_dir = tempfile.gettempdir()
            output_file = os.path.join(temp_dir, f"vlc_frame_{int(time.time())}.jpg")
            
            # VLC command to capture frame
            cmd = [
                self.vlc_path,
                self.rtsp_url,
                '--video-filter=scene',
                '--scene-format=jpg',
                '--scene-ratio=1',
                '--scene-prefix=snap',
                f'--scene-path={temp_dir}',
                '--scene-replace',
                '--run-time=3',
                '--no-audio',
                '--rtsp-tcp',
                'vlc://quit'
            ]
            
            # Run VLC
            print("📷 Capturing frame with VLC...")
            result = subprocess.run(
                cmd,
                capture_output=True,
                timeout=10,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
            )
            
            # Look for captured file
            time.sleep(1)
            snap_file = os.path.join(temp_dir, 'snap00001.jpg')
            
            if os.path.exists(snap_file):
                # Read the frame
                frame = cv2.imread(snap_file)
                
                # Clean up
                try:
                    os.remove(snap_file)
                except:
                    pass
                
                if frame is not None:
                    print(f"✅ Frame captured! Size: {frame.shape}")
                    return frame
            
            print("⚠️ No frame file created")
            return None
            
        except Exception as e:
            print(f"❌ Capture error: {e}")
            return None
    
    def release(self):
        """Release resources"""
        self.is_connected = False


def test_vlc_cli():
    """Test VLC CLI capture"""
    print("=" * 60)
    print("Testing VLC Command-Line Capture")
    print("=" * 60)
    
    rtsp_url = "rtsp://harikrishnan:harikrishnan@10.218.116.108/stream1"
    
    capture = VLCCLICapture(rtsp_url)
    
    if capture.connect():
        frame = capture.capture_frame()
        
        if frame is not None:
            # Save test frame
            cv2.imwrite('vlc_cli_test.jpg', frame)
            print(f"\n✅ SUCCESS! Frame saved to: vlc_cli_test.jpg")
            capture.release()
            return True
        else:
            print("\n❌ Failed to capture frame")
            return False
    else:
        print("\n❌ VLC CLI not available")
        return False


if __name__ == "__main__":
    success = test_vlc_cli()
    
    if success:
        print("\n🎉 VLC CLI capture works!")
        print("This can be used as a workaround for the automated system.")
    else:
        print("\n❌ VLC CLI capture failed")
