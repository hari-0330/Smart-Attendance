#!/usr/bin/env python3
"""
Automated RTSP Attendance System
Captures frames from RTSP stream and processes them automatically
"""

import cv2
import numpy as np
import threading
import time
import subprocess
import os
import tempfile
import face_recognition
from datetime import datetime, timedelta
from pymongo import MongoClient
import base64
import io

# Try to import VLC for better RTSP support
try:
    from vlc_rtsp_capture import VLCRTSPCapture, VLC_INSTALLED
    VLC_AVAILABLE = VLC_INSTALLED
    if VLC_AVAILABLE:
        print("✅ VLC support available")
    else:
        print("⚠️ VLC not installed, using OpenCV only")
except Exception as e:
    VLC_AVAILABLE = False
    print(f"⚠️ VLC support not available: {e}")

class AutomatedRTSPProcessor:
    def __init__(self, rtsp_url, stream_id="auto_rtsp"):
        self.rtsp_url = rtsp_url
        self.stream_id = stream_id
        self.is_running = False
        self.processing_thread = None
        self.lock = threading.Lock()
        self.last_frame = None
        self.last_processed = None
        self.cap = None  # Persistent video capture (OpenCV)
        self.vlc_cap = None  # VLC capture
        self.use_vlc = VLC_AVAILABLE  # Prefer VLC if available
        
        # Database connection
        self.client = MongoClient("mongodb://localhost:27017/")
        self.db = self.client["face_reco"]
        self.students_col = self.db["students"]
        self.attendance_col = self.db["attendance"]
        
        # Processing settings
        self.processing_interval = 5  # Process every 5 seconds
        self.confidence_threshold = 75  # 75% confidence required
        self.tolerance = 0.25  # Face matching tolerance
        
    def _initialize_connection(self):
        """Initialize persistent RTSP connection"""
        print(f"🔌 Connecting to RTSP stream: {self.rtsp_url}")
        
        # Try VLC first if available
        if VLC_AVAILABLE:
            try:
                print("   Trying VLC...")
                self.vlc_cap = VLCRTSPCapture(self.rtsp_url)
                if self.vlc_cap.connect():
                    print("   VLC connected, testing frame capture...")
                    # Test frame capture
                    test_frame = self.vlc_cap.capture_frame()
                    if test_frame is not None:
                        print(f"   ✅ Connected successfully with VLC! Frame size: {test_frame.shape}")
                        self.use_vlc = True
                        return True
                    else:
                        print("   ⚠️ VLC connected but couldn't capture frame")
                        print("   This might be due to camera stream format or VLC configuration")
                        self.vlc_cap.release()
                        self.vlc_cap = None
                else:
                    print("   ❌ VLC failed to connect to stream")
            except Exception as e:
                print(f"   ❌ VLC error: {e}")
                import traceback
                traceback.print_exc()
                self.vlc_cap = None
        
        # Fall back to OpenCV with FFmpeg
        print("   Trying OpenCV with FFmpeg...")
        
        # Set FFmpeg options via environment
        os.environ['OPENCV_FFMPEG_CAPTURE_OPTIONS'] = 'rtsp_transport;tcp|timeout;5000000'
        
        try:
            print(f"      Opening RTSP stream with FFmpeg backend...")
            
            # Use CAP_FFMPEG explicitly with optimized settings
            cap = cv2.VideoCapture(self.rtsp_url, cv2.CAP_FFMPEG)
            
            # Configure for RTSP with shorter timeouts
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            cap.set(cv2.CAP_PROP_OPEN_TIMEOUT_MSEC, 10000)  # 10 second timeout
            cap.set(cv2.CAP_PROP_READ_TIMEOUT_MSEC, 10000)  # 10 second read timeout
            
            if cap.isOpened():
                print(f"      Stream opened, testing frame capture...")
                # Try to read frames with timeout
                for attempt in range(3):
                    ret, frame = cap.read()
                    if ret and frame is not None and frame.size > 0:
                        print(f"      ✅ Connected successfully with FFmpeg! Frame size: {frame.shape}")
                        self.cap = cap
                        self.use_vlc = False
                        return True
                    print(f"      Attempt {attempt + 1}/3 failed, retrying...")
                    time.sleep(1)
                
                cap.release()
                print(f"      ❌ FFmpeg opened but couldn't read frames")
            else:
                print(f"      ❌ FFmpeg failed to open stream")
                cap.release()
                
        except Exception as e:
            print(f"      ❌ FFmpeg error: {e}")
            import traceback
            traceback.print_exc()
        
        print("❌ All connection methods failed")
        return False
    
    def start_processing(self):
        """Start automated processing"""
        if self.is_running:
            return False
        
        # Initialize connection first
        if not self._initialize_connection():
            print("❌ Failed to connect to RTSP stream")
            return False
            
        self.is_running = True
        self.processing_thread = threading.Thread(target=self._process_loop)
        self.processing_thread.daemon = True
        self.processing_thread.start()
        
        print(f"✅ Started automated RTSP processing for {self.stream_id}")
        return True
    
    def stop_processing(self):
        """Stop automated processing"""
        self.is_running = False
        if self.processing_thread:
            self.processing_thread.join()
        
        # Release VLC capture
        if self.vlc_cap:
            self.vlc_cap.release()
            self.vlc_cap = None
        
        # Release OpenCV capture
        if self.cap:
            self.cap.release()
            self.cap = None
        
        print(f"⏹️ Stopped automated RTSP processing for {self.stream_id}")
    
    def _process_loop(self):
        """Main processing loop"""
        while self.is_running:
            try:
                # Capture frame from RTSP stream
                frame = self._capture_frame()
                if frame is not None:
                    self.last_frame = frame
                    self.last_processed = time.time()
                    
                    # Process frame for attendance
                    self._process_attendance(frame)
                else:
                    print(f"⚠️ No frame captured from {self.stream_id}")
                
                # Wait before next processing
                time.sleep(self.processing_interval)
                
            except Exception as e:
                print(f"❌ Error in processing loop: {e}")
                time.sleep(2)  # Wait before retry
    
    def _capture_frame(self):
        """Capture frame from persistent RTSP connection"""
        # Use VLC if available
        if self.use_vlc and self.vlc_cap:
            try:
                frame = self.vlc_cap.capture_frame()
                if frame is not None:
                    return frame
                else:
                    print("⚠️ VLC frame capture failed, reconnecting...")
                    self.vlc_cap.release()
                    self.vlc_cap = None
                    if self._initialize_connection():
                        return self._capture_frame()
                    return None
            except Exception as e:
                print(f"❌ VLC capture error: {e}")
                self.vlc_cap = None
                return None
        
        # Use OpenCV
        if not self.cap or not self.cap.isOpened():
            print("❌ Connection lost, attempting to reconnect...")
            if not self._initialize_connection():
                return None
        
        try:
            # Read frame from persistent connection
            ret, frame = self.cap.read()
            
            if ret and frame is not None and frame.size > 0:
                return frame
            else:
                print("⚠️ Failed to read frame, reconnecting...")
                # Try to reconnect
                if self.cap:
                    self.cap.release()
                    self.cap = None
                
                if self._initialize_connection():
                    ret, frame = self.cap.read()
                    if ret and frame is not None:
                        return frame
                
                return None
                
        except Exception as e:
            print(f"❌ Frame capture error: {e}")
            # Try to reconnect on error
            if self.cap:
                self.cap.release()
                self.cap = None
            return None
    
    def _capture_frame_ffmpeg(self):
        """Capture frame using FFmpeg as fallback"""
        # First try simple OpenCV without backend specification
        try:
            print("🔄 Trying simple OpenCV capture...")
            cap = cv2.VideoCapture(self.rtsp_url)
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            
            if cap.isOpened():
                # Discard first few frames (they might be corrupted)
                for _ in range(3):
                    cap.read()
                
                # Now read the actual frame
                ret, frame = cap.read()
                cap.release()
                
                if ret and frame is not None and frame.size > 0:
                    print("✅ Frame captured via simple OpenCV")
                    return frame
            else:
                cap.release()
        except Exception as e:
            print(f"⚠️ Simple OpenCV failed: {e}")
        
        # If simple OpenCV fails, try FFmpeg command line
        try:
            print("🔄 Trying FFmpeg command line...")
            # Create temporary file
            with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as temp_file:
                temp_path = temp_file.name
            
            # FFmpeg command to capture single frame
            ffmpeg_cmd = [
                'ffmpeg',
                '-rtsp_transport', 'tcp',  # Use TCP instead of UDP
                '-i', self.rtsp_url,
                '-vframes', '1',  # Capture only 1 frame
                '-q:v', '2',  # High quality
                '-y',  # Overwrite output
                temp_path
            ]
            
            # Run FFmpeg
            result = subprocess.run(
                ffmpeg_cmd,
                capture_output=True,
                timeout=10,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
            )
            
            if result.returncode == 0 and os.path.exists(temp_path):
                # Read the captured frame
                frame = cv2.imread(temp_path)
                os.unlink(temp_path)  # Clean up
                if frame is not None:
                    print("✅ Frame captured via FFmpeg")
                    return frame
            else:
                if os.path.exists(temp_path):
                    os.unlink(temp_path)
                print(f"❌ FFmpeg failed with return code {result.returncode}")
                
        except FileNotFoundError:
            print("❌ FFmpeg not found. Install FFmpeg and add to PATH.")
        except Exception as e:
            print(f"❌ FFmpeg capture failed: {e}")
        
        return None
    
    def _process_attendance(self, frame):
        """Process frame for attendance marking"""
        try:
            # Convert to RGB for face recognition
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Detect faces
            face_locations = face_recognition.face_locations(rgb_frame, model="hog")
            face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
            
            if not face_encodings:
                print(f"📷 No faces detected in {self.stream_id}")
                return
            
            print(f"👥 Detected {len(face_encodings)} faces in {self.stream_id}")
            
            # Get all students
            students = list(self.students_col.find())
            if not students:
                print("❌ No students registered")
                return
            
            # Process each detected face
            recognized_count = 0
            now = datetime.now()
            hour_start = now.replace(minute=0, second=0, microsecond=0)
            hour_end = hour_start + timedelta(hours=1)
            
            for i, encoding in enumerate(face_encodings):
                encoding_np = np.array(encoding)
                best_match = None
                best_distance = float('inf')
                best_confidence = 0
                
                # Find best match among students
                for student in students:
                    try:
                        known_encoding = np.array(student["face_encoding"])
                        distance = face_recognition.face_distance([known_encoding], encoding_np)[0]
                        confidence = (1 - distance) * 100
                        
                        if (distance < best_distance and 
                            distance <= self.tolerance and 
                            confidence >= self.confidence_threshold):
                            best_distance = distance
                            best_confidence = confidence
                            best_match = student
                    except Exception:
                        continue
                
                if best_match:
                    # Check if already marked this hour
                    exists = self.attendance_col.find_one({
                        "roll": best_match["roll"],
                        "timestamp": {"$gte": hour_start, "$lt": hour_end}
                    })
                    
                    if not exists:
                        # Mark attendance
                        self.attendance_col.insert_one({
                            "roll": best_match["roll"],
                            "name": best_match["name"],
                            "timestamp": now,
                            "confidence": best_confidence,
                            "source": "automated_rtsp",
                            "stream_id": self.stream_id
                        })
                        
                        print(f"✅ Marked attendance for {best_match['name']} ({best_match['roll']}) - Confidence: {best_confidence:.1f}%")
                        recognized_count += 1
                    else:
                        print(f"⏭️ {best_match['name']} already marked this hour")
                else:
                    print(f"❌ Face {i+1}: No registered student match")
            
            if recognized_count > 0:
                print(f"🎉 Processed {recognized_count} new attendance records")
            
        except Exception as e:
            print(f"❌ Error processing attendance: {e}")
    
    def get_status(self):
        """Get processing status"""
        with self.lock:
            return {
                "is_running": self.is_running,
                "last_processed": self.last_processed,
                "has_frame": self.last_frame is not None,
                "stream_id": self.stream_id,
                "rtsp_url": self.rtsp_url
            }
    
    def get_latest_frame(self):
        """Get latest captured frame"""
        with self.lock:
            return self.last_frame.copy() if self.last_frame is not None else None

# Global processor instance
_processor = None

def start_automated_rtsp(rtsp_url, stream_id="auto_rtsp"):
    """Start automated RTSP processing"""
    global _processor
    
    if _processor and _processor.is_running:
        print("⚠️ Automated RTSP already running")
        return False
    
    _processor = AutomatedRTSPProcessor(rtsp_url, stream_id)
    return _processor.start_processing()

def stop_automated_rtsp():
    """Stop automated RTSP processing"""
    global _processor
    
    if _processor:
        _processor.stop_processing()
        _processor = None
        return True
    return False

def get_automated_status():
    """Get automated processing status"""
    global _processor
    
    if _processor:
        return _processor.get_status()
    return None

def get_automated_frame():
    """Get latest frame from automated processing"""
    global _processor
    
    if _processor:
        return _processor.get_latest_frame()
    return None

# Test function
def test_automated_rtsp():
    """Test automated RTSP processing"""
    rtsp_url = "rtsp://harikrishnan:harikrishnan@10.120.242.108/stream1"
    
    print("🤖 Testing Automated RTSP Processing")
    print("=" * 50)
    
    # Start processing
    if start_automated_rtsp(rtsp_url, "test_stream"):
        print("✅ Automated processing started")
        
        # Monitor for 30 seconds
        for i in range(6):  # 6 * 5 seconds = 30 seconds
            time.sleep(5)
            status = get_automated_status()
            if status:
                print(f"📊 Status: Running={status['is_running']}, HasFrame={status['has_frame']}")
            else:
                print("❌ No status available")
        
        # Stop processing
        stop_automated_rtsp()
        print("⏹️ Automated processing stopped")
        return True
    else:
        print("❌ Failed to start automated processing")
        return False

if __name__ == "__main__":
    success = test_automated_rtsp()
    print("\n" + "=" * 50)
    if success:
        print("🎉 Automated RTSP test completed")
    else:
        print("❌ Automated RTSP test failed")




