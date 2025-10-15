#!/usr/bin/env python3
"""
Debug screenshot capture to see what's being captured
"""

import cv2
import numpy as np
from PIL import ImageGrab
import face_recognition
import time

def test_screenshot_capture():
    """Test and debug screenshot capture"""
    
    print("=" * 60)
    print("Screenshot Capture Debug")
    print("=" * 60)
    print("\n📸 Capturing screenshot in 3 seconds...")
    print("Make sure VLC is visible on screen!\n")
    
    time.sleep(3)
    
    # Capture screenshot
    print("📷 Capturing...")
    screenshot = ImageGrab.grab()
    frame = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
    
    # Save original
    cv2.imwrite('debug_screenshot.jpg', frame)
    print(f"✅ Screenshot saved: debug_screenshot.jpg")
    print(f"   Size: {frame.shape}")
    
    # Detect faces
    print("\n🔍 Detecting faces...")
    small_frame = cv2.resize(frame, (0, 0), fx=0.5, fy=0.5)
    rgb_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
    
    face_locations = face_recognition.face_locations(rgb_frame)
    
    print(f"   Found {len(face_locations)} face(s)")
    
    if len(face_locations) > 0:
        # Draw rectangles around faces
        for (top, right, bottom, left) in face_locations:
            # Scale back up
            top *= 2
            right *= 2
            bottom *= 2
            left *= 2
            
            cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
        
        cv2.imwrite('debug_faces_detected.jpg', frame)
        print(f"✅ Faces marked in: debug_faces_detected.jpg")
        
        # Try face recognition
        face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
        print(f"   Generated {len(face_encodings)} face encoding(s)")
        
    else:
        print("❌ No faces detected!")
        print("\n💡 Possible reasons:")
        print("   1. No person visible in the camera view")
        print("   2. Face too small (person too far from camera)")
        print("   3. Poor lighting")
        print("   4. Face not clearly visible")
        print("   5. VLC window not visible on screen")
    
    print("\n" + "=" * 60)
    print("Check the saved images to see what was captured!")
    print("=" * 60)

if __name__ == "__main__":
    test_screenshot_capture()
