#!/usr/bin/env python3
"""
Screenshot-Based Automated Attendance
Captures screenshots from a window (VLC or camera app) and processes them
"""

import cv2
import numpy as np
import face_recognition
from pymongo import MongoClient
from datetime import datetime, timedelta
import threading
import time
from PIL import ImageGrab
import pyautogui

class ScreenshotAutomation:
    """Automated attendance using screenshot capture"""
    
    def __init__(self, region=None):
        """
        Initialize screenshot automation
        region: tuple (x, y, width, height) for capture area, or None for full screen
        """
        self.region = region
        self.is_running = False
        self.processing_thread = None
        self.last_processed = {}
        
        # Database connection
        self.client = MongoClient("mongodb://localhost:27017/")
        self.db = self.client["face_reco"]
        self.students_col = self.db["students"]
        self.attendance_col = self.db["attendance"]
        
        # Settings
        self.processing_interval = 5  # Process every 5 seconds
        self.confidence_threshold = 50  # Lower threshold for screenshot-based detection
        self.tolerance = 0.6  # Higher tolerance for screenshot quality
        
        # Load known faces
        self.known_faces = []
        self.known_names = []
        self._load_known_faces()
    
    def _load_known_faces(self):
        """Load known faces from database"""
        students = list(self.students_col.find({}))
        
        for student in students:
            if "face_encoding" in student and student["face_encoding"]:
                try:
                    encoding = np.array(student["face_encoding"])
                    self.known_faces.append(encoding)
                    self.known_names.append(student["name"])
                except Exception as e:
                    pass
    
    def set_capture_region(self, x, y, width, height):
        """Set the screen region to capture"""
        self.region = (x, y, width, height)
    
    def capture_screenshot(self):
        """Capture screenshot from specified region"""
        try:
            if self.region:
                x, y, width, height = self.region
                screenshot = ImageGrab.grab(bbox=(x, y, x + width, y + height))
            else:
                screenshot = ImageGrab.grab()
            
            # Convert to OpenCV format
            frame = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
            return frame
        except Exception as e:
            return None
    
    def _process_frame(self, frame):
        """Process frame for face recognition"""
        if frame is None or frame.size == 0:
            return []
        
        # Resize for faster processing
        small_frame = cv2.resize(frame, (0, 0), fx=0.5, fy=0.5)
        rgb_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
        
        # Detect faces
        face_locations = face_recognition.face_locations(rgb_frame)
        face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
        
        recognized = []
        
        for face_encoding in face_encodings:
            # Compare with known faces
            matches = face_recognition.compare_faces(
                self.known_faces, 
                face_encoding, 
                tolerance=self.tolerance
            )
            face_distances = face_recognition.face_distance(self.known_faces, face_encoding)
            
            if len(face_distances) > 0:
                best_match_index = np.argmin(face_distances)
                
                if matches[best_match_index]:
                    confidence = (1 - face_distances[best_match_index]) * 100
                    
                    if confidence >= self.confidence_threshold:
                        name = self.known_names[best_match_index]
                        recognized.append({
                            "name": name,
                            "confidence": confidence
                        })
        
        return recognized
    
    def _mark_attendance(self, name, confidence):
        """Mark attendance for a student"""
        now = datetime.now()
        today = now.strftime("%Y-%m-%d")
        current_time = now.strftime("%H:%M:%S")
        
        # Check if already marked today
        existing = self.attendance_col.find_one({
            "name": name,
            "date": today
        })
        
        if existing:
            return False
        
        # Check cooldown (don't mark same person within 1 hour)
        if name in self.last_processed:
            time_diff = (now - self.last_processed[name]).total_seconds()
            if time_diff < 3600:  # 1 hour cooldown
                return False
        
        # Mark attendance
        attendance_record = {
            "name": name,
            "date": today,
            "time": current_time,
            "confidence": confidence,
            "method": "screenshot_automation",
            "timestamp": now
        }
        
        self.attendance_col.insert_one(attendance_record)
        self.last_processed[name] = now
        
        # Log attendance marking
        print(f"✅ Attendance marked: {name} at {current_time} ({confidence:.1f}%)")
        
        return True
    
    def _processing_loop(self):
        """Main processing loop"""
        while self.is_running:
            try:
                # Capture screenshot
                frame = self.capture_screenshot()
                
                if frame is not None:
                    # Enhance image quality
                    enhanced = cv2.convertScaleAbs(frame, alpha=1.2, beta=10)
                    
                    # Resize for faster processing
                    small_frame = cv2.resize(enhanced, (0, 0), fx=0.5, fy=0.5)
                    rgb_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
                    
                    # Detect faces
                    face_locations = face_recognition.face_locations(rgb_frame)
                    
                    if len(face_locations) > 0:
                        # Try to recognize
                        face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
                        
                        for face_encoding in face_encodings:
                            # Compare with known faces
                            matches = face_recognition.compare_faces(
                                self.known_faces, 
                                face_encoding, 
                                tolerance=self.tolerance
                            )
                            face_distances = face_recognition.face_distance(self.known_faces, face_encoding)
                            
                            if len(face_distances) > 0:
                                best_match_index = np.argmin(face_distances)
                                confidence = (1 - face_distances[best_match_index]) * 100
                                
                                if matches[best_match_index] and confidence >= self.confidence_threshold:
                                    name = self.known_names[best_match_index]
                                    print(f"👤 Face recognized: {name} ({confidence:.1f}%)")
                                    self._mark_attendance(name, confidence)
                
                # Wait before next capture
                time.sleep(self.processing_interval)
                
            except Exception as e:
                time.sleep(5)
    
    def start(self):
        """Start automated processing"""
        if self.is_running:
            return False
        
        self.is_running = True
        self.processing_thread = threading.Thread(target=self._processing_loop, daemon=True)
        self.processing_thread.start()
        return True
    
    def stop(self):
        """Stop automated processing"""
        self.is_running = False
        if self.processing_thread:
            self.processing_thread.join()
    
    def get_status(self):
        """Get current status"""
        return {
            "is_running": self.is_running,
            "known_faces": len(self.known_faces),
            "region": self.region,
            "last_processed_count": len(self.last_processed)
        }


# Global instance
screenshot_automation = None

def start_screenshot_automation(region=None):
    """Start screenshot automation"""
    global screenshot_automation
    
    if screenshot_automation is None:
        screenshot_automation = ScreenshotAutomation(region)
    
    return screenshot_automation.start()

def stop_screenshot_automation():
    """Stop screenshot automation"""
    global screenshot_automation
    
    if screenshot_automation:
        screenshot_automation.stop()
        return True
    return False

def get_screenshot_status():
    """Get automation status"""
    global screenshot_automation
    
    if screenshot_automation:
        return screenshot_automation.get_status()
    return {"is_running": False}

def set_capture_region(x, y, width, height):
    """Set capture region"""
    global screenshot_automation
    
    if screenshot_automation:
        screenshot_automation.set_capture_region(x, y, width, height)
        return True
    return False
