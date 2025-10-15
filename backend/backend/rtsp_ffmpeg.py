#!/usr/bin/env python3
"""
Alternative RTSP handler using FFmpeg
This provides a fallback when OpenCV cannot connect to RTSP streams
"""

import subprocess
import cv2
import numpy as np
import threading
import time
import os
import tempfile

class RTSPFFmpegHandler:
    def __init__(self):
        self.processes = {}
        self.temp_files = {}
        self.lock = threading.Lock()
    
    def start_stream(self, stream_id: str, rtsp_url: str):
        """Start RTSP stream using FFmpeg"""
        try:
            # Create temporary file for frame capture
            temp_file = tempfile.NamedTemporaryFile(suffix='.jpg', delete=False)
            temp_file.close()
            self.temp_files[stream_id] = temp_file.name
            
            # FFmpeg command to capture frames from RTSP
            ffmpeg_cmd = [
                'ffmpeg',
                '-i', rtsp_url,
                '-vf', 'fps=1/2',  # Capture every 2 seconds
                '-update', '1',    # Overwrite the same file
                '-y',              # Overwrite output files
                temp_file.name
            ]
            
            # Start FFmpeg process
            process = subprocess.Popen(
                ffmpeg_cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
            )
            
            self.processes[stream_id] = {
                'process': process,
                'url': rtsp_url,
                'temp_file': temp_file.name,
                'active': True,
                'last_frame': None,
                'last_processed': None
            }
            
            print(f"Started FFmpeg process for {stream_id}")
            return True
            
        except Exception as e:
            print(f"Error starting FFmpeg stream {stream_id}: {e}")
            return False
    
    def stop_stream(self, stream_id: str):
        """Stop RTSP stream"""
        with self.lock:
            if stream_id in self.processes:
                self.processes[stream_id]['active'] = False
                process = self.processes[stream_id]['process']
                process.terminate()
                process.wait()
                
                # Clean up temp file
                if stream_id in self.temp_files:
                    try:
                        os.unlink(self.temp_files[stream_id])
                    except:
                        pass
                    del self.temp_files[stream_id]
                
                del self.processes[stream_id]
    
    def get_latest_frame(self, stream_id: str):
        """Get latest frame from FFmpeg output"""
        with self.lock:
            if stream_id not in self.processes:
                return None
            
            stream_info = self.processes[stream_id]
            if not stream_info['active']:
                return None
            
            try:
                temp_file = stream_info['temp_file']
                if os.path.exists(temp_file):
                    # Read the image file
                    frame = cv2.imread(temp_file)
                    if frame is not None:
                        stream_info['last_frame'] = frame
                        stream_info['last_processed'] = time.time()
                        return frame.copy()
            except Exception as e:
                print(f"Error reading frame from {stream_id}: {e}")
            
            return None
    
    def is_stream_active(self, stream_id: str):
        """Check if stream is active"""
        with self.lock:
            return stream_id in self.processes and self.processes[stream_id]['active']
    
    def get_stream_status(self, stream_id: str):
        """Get stream status"""
        with self.lock:
            if stream_id not in self.processes:
                return None
            
            stream_info = self.processes[stream_id]
            return {
                'active': stream_info['active'],
                'last_processed': stream_info['last_processed'],
                'has_frame': stream_info['last_frame'] is not None
            }

# Test function
def test_ffmpeg_rtsp():
    """Test FFmpeg RTSP connection"""
    rtsp_url = "rtsp://harikrishnan:harikrishnan@10.120.242.108/stream1"
    
    print("🔍 Testing FFmpeg RTSP Connection")
    print("=" * 50)
    
    handler = RTSPFFmpegHandler()
    
    try:
        # Start stream
        if handler.start_stream("test", rtsp_url):
            print("✅ FFmpeg stream started")
            
            # Wait for frames
            print("📹 Waiting for frames...")
            for i in range(10):  # Try for 10 seconds
                frame = handler.get_latest_frame("test")
                if frame is not None:
                    height, width = frame.shape[:2]
                    print(f"✅ Got frame: {width}x{height}")
                    
                    # Save test frame
                    cv2.imwrite('ffmpeg_test_frame.jpg', frame)
                    print("💾 Saved test frame as 'ffmpeg_test_frame.jpg'")
                    
                    handler.stop_stream("test")
                    return True
                
                time.sleep(1)
                print(f"⏳ Waiting... ({i+1}/10)")
            
            print("❌ No frames received")
            handler.stop_stream("test")
            return False
        else:
            print("❌ Failed to start FFmpeg stream")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        handler.stop_stream("test")
        return False

if __name__ == "__main__":
    success = test_ffmpeg_rtsp()
    print("\n" + "=" * 50)
    if success:
        print("🎉 FFmpeg RTSP test PASSED")
    else:
        print("❌ FFmpeg RTSP test FAILED")
        print("💡 Make sure FFmpeg is installed and accessible")



