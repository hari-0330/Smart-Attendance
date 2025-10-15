#!/usr/bin/env python3
"""
VLC-based RTSP Frame Capture
Uses VLC's Python bindings to capture frames from RTSP streams
"""

try:
    import vlc
    VLC_INSTALLED = True
except Exception as e:
    VLC_INSTALLED = False
    print(f"⚠️ VLC not available: {e}")

import cv2
import numpy as np
import time
import tempfile
import os
from pathlib import Path

class VLCRTSPCapture:
    """Capture frames from RTSP stream using VLC"""
    
    def __init__(self, rtsp_url):
        if not VLC_INSTALLED:
            raise ImportError("VLC is not installed")
        self.rtsp_url = rtsp_url
        self.instance = None
        self.player = None
        self.is_connected = False
        
    def connect(self):
        """Connect to RTSP stream"""
        if not VLC_INSTALLED:
            return False
        try:
            print(f"🔌 Connecting to RTSP via VLC: {self.rtsp_url}")
            
            # Create VLC instance with more options
            vlc_args = [
                '--quiet',
                '--no-video-title-show',
                '--network-caching=1000',
                '--rtsp-tcp',  # Force TCP
                '--rtsp-frame-buffer-size=500000',
            ]
            self.instance = vlc.Instance(vlc_args)
            self.player = self.instance.media_player_new()
            
            # Set media with options
            media = self.instance.media_new(self.rtsp_url)
            media.add_option(':network-caching=1000')
            media.add_option(':rtsp-tcp')
            media.add_option(':rtsp-frame-buffer-size=500000')
            media.add_option(':live-caching=1000')
            
            self.player.set_media(media)
            
            # Start playing
            self.player.play()
            
            # Wait for stream to start (give it more time)
            print("   Waiting for VLC to connect...")
            max_wait = 15  # 15 seconds total
            for i in range(max_wait * 2):  # Check every 0.5 seconds
                time.sleep(0.5)
                state = self.player.get_state()
                
                # Print state changes
                if i % 4 == 0:  # Every 2 seconds
                    print(f"   VLC state: {state}")
                
                # Check for success
                if state == vlc.State.Playing:
                    print(f"   ✅ VLC is now playing!")
                    self.is_connected = True
                    time.sleep(1)  # Extra buffer time
                    return True
                
                # Check for failure
                if state == vlc.State.Error or state == vlc.State.Ended:
                    print(f"   ❌ VLC failed with state: {state}")
                    return False
            
            # Timeout - check final state
            final_state = self.player.get_state()
            if self.player.is_playing() or final_state == vlc.State.Playing:
                self.is_connected = True
                print("✅ VLC connected successfully (after timeout)!")
                return True
            else:
                print(f"❌ VLC connection timeout. Final state: {final_state}")
                return False
                
        except Exception as e:
            print(f"❌ VLC connection error: {e}")
            return False
    
    def capture_frame(self):
        """Capture a single frame from the stream"""
        if not self.is_connected or not self.player:
            return None
        
        try:
            # Make sure player is still playing
            if not self.player.is_playing():
                print("⚠️ VLC not playing, attempting to resume...")
                self.player.play()
                time.sleep(1)
            
            # Create temporary file for snapshot
            temp_dir = tempfile.gettempdir()
            snapshot_path = os.path.join(temp_dir, f"vlc_snapshot_{int(time.time() * 1000)}.png")
            
            # Take snapshot (0 = video track, 0,0 = original size)
            result = self.player.video_take_snapshot(0, snapshot_path, 0, 0)
            
            if result == 0:
                # Wait for file to be written (VLC needs time)
                max_wait = 2.0  # seconds
                wait_interval = 0.1
                elapsed = 0
                
                while elapsed < max_wait:
                    if os.path.exists(snapshot_path) and os.path.getsize(snapshot_path) > 1000:
                        # File exists and has content
                        time.sleep(0.1)  # Extra wait to ensure file is complete
                        
                        # Read the image
                        frame = cv2.imread(snapshot_path)
                        
                        # Clean up
                        try:
                            os.remove(snapshot_path)
                        except:
                            pass
                        
                        if frame is not None and frame.size > 0:
                            return frame
                        break
                    
                    time.sleep(wait_interval)
                    elapsed += wait_interval
                
                # Clean up if file exists but couldn't read
                if os.path.exists(snapshot_path):
                    try:
                        os.remove(snapshot_path)
                    except:
                        pass
            
            return None
            
        except Exception as e:
            print(f"❌ Frame capture error: {e}")
            return None
    
    def release(self):
        """Release VLC resources"""
        try:
            if self.player:
                self.player.stop()
                self.player.release()
            if self.instance:
                self.instance.release()
            self.is_connected = False
            print("🔌 VLC connection released")
        except Exception as e:
            print(f"⚠️ Error releasing VLC: {e}")


def test_vlc_capture(rtsp_url):
    """Test VLC RTSP capture"""
    print("=" * 60)
    print("Testing VLC RTSP Capture")
    print("=" * 60)
    
    capture = VLCRTSPCapture(rtsp_url)
    
    if capture.connect():
        print("\n📷 Attempting to capture frame...")
        
        # Try to capture a frame
        for attempt in range(3):
            print(f"   Attempt {attempt + 1}...")
            frame = capture.capture_frame()
            
            if frame is not None:
                print(f"   ✅ Frame captured! Size: {frame.shape}")
                
                # Save test image
                test_path = "vlc_test_frame.jpg"
                cv2.imwrite(test_path, frame)
                print(f"   💾 Saved test frame to: {test_path}")
                
                capture.release()
                return True
            
            time.sleep(1)
        
        print("   ❌ Failed to capture frame after 3 attempts")
        capture.release()
        return False
    else:
        print("❌ Failed to connect to RTSP stream")
        return False


if __name__ == "__main__":
    # Test with default URL
    rtsp_url = "rtsp://harikrishnan:harikrishnan@10.218.116.108/stream1"
    
    import sys
    if len(sys.argv) > 1:
        rtsp_url = sys.argv[1]
    
    success = test_vlc_capture(rtsp_url)
    
    if success:
        print("\n🎉 VLC RTSP capture is working!")
    else:
        print("\n❌ VLC RTSP capture failed")
