from fastapi import FastAPI, UploadFile, File, Form, Request, Query, Body
from fastapi import APIRouter
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pymongo import MongoClient
import face_recognition
import numpy as np
import cv2
import os
import threading
import time
import asyncio
from datetime import datetime, timedelta
from typing import List
from bson import ObjectId
from twilio.rest import Client
from dotenv import load_dotenv
from pymongo import MongoClient
import base64
import io

load_dotenv()  # Load .env file

router = APIRouter()
TWILIO_SID = os.getenv("TWILIO_SID")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_WHATSAPP = os.getenv("TWILIO_WHATSAPP")
twilio_client = Client(TWILIO_SID, TWILIO_AUTH_TOKEN)

def send_whatsapp_message(to_number: str, message: str):
    # Skip WhatsApp if credentials not configured
    if not TWILIO_SID or not TWILIO_AUTH_TOKEN or not TWILIO_WHATSAPP:
        print("⚠️ WhatsApp disabled - Twilio credentials not configured")
        return
    
    try:
        twilio_client.messages.create(
            from_=TWILIO_WHATSAPP,
            body=message,
            to=f"whatsapp:{to_number}"
        )
        print(f"✅ WhatsApp sent to {to_number}")
    except Exception as e:
        print("❌ WhatsApp error:", str(e))


app = FastAPI()

# ✅ Allow requests from frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"],  # React dev server URLs
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# MongoDB setup
client = MongoClient("mongodb://localhost:27017/")
db = client["face_reco"]
students_col = db["students"]
attendance_col = db["attendance"]

# RTSP Stream Management
class RTSPStreamManager:
    def __init__(self):
        self.streams = {}
        self.active_streams = {}
        self.lock = threading.Lock()
    
    def add_stream(self, stream_id: str, rtsp_url: str):
        """Add a new RTSP stream"""
        with self.lock:
            self.streams[stream_id] = {
                'url': rtsp_url,
                'cap': None,
                'active': False,
                'last_frame': None,
                'last_processed': None,
                'thread': None
            }
    
    def start_stream(self, stream_id: str):
        """Start processing an RTSP stream"""
        if stream_id not in self.streams:
            return False
        
        with self.lock:
            if self.streams[stream_id]['active']:
                return True
            
            try:
                cap = cv2.VideoCapture(self.streams[stream_id]['url'])
                
                # Configure for RTSP streams
                cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Reduce buffer size
                cap.set(cv2.CAP_PROP_FPS, 10)  # Set frame rate
                
                # Try to read a frame to test connection
                ret, frame = cap.read()
                if not ret or frame is None:
                    print(f"Failed to read frame from RTSP stream: {self.streams[stream_id]['url']}")
                    cap.release()
                    return False
                
                print(f"Successfully connected to RTSP stream: {self.streams[stream_id]['url']}")
                self.streams[stream_id]['cap'] = cap
                self.streams[stream_id]['active'] = True
                
                # Start processing thread
                thread = threading.Thread(target=self._process_stream, args=(stream_id,))
                thread.daemon = True
                thread.start()
                self.streams[stream_id]['thread'] = thread
                
                return True
            except Exception as e:
                print(f"Error starting stream {stream_id}: {e}")
                return False
    
    def stop_stream(self, stream_id: str):
        """Stop processing an RTSP stream"""
        with self.lock:
            if stream_id in self.streams:
                self.streams[stream_id]['active'] = False
                if self.streams[stream_id]['cap']:
                    self.streams[stream_id]['cap'].release()
    
    def _process_stream(self, stream_id: str):
        """Process RTSP stream in background thread"""
        consecutive_failures = 0
        max_failures = 5
        
        while self.streams[stream_id]['active']:
            try:
                cap = self.streams[stream_id]['cap']
                if cap and cap.isOpened():
                    ret, frame = cap.read()
                    if ret and frame is not None:
                        # Reset failure counter on successful read
                        consecutive_failures = 0
                        
                        # Resize frame for processing
                        height, width = frame.shape[:2]
                        if width > 800:
                            scale = 800 / width
                            new_width = 800
                            new_height = int(height * scale)
                            frame = cv2.resize(frame, (new_width, new_height))
                        
                        self.streams[stream_id]['last_frame'] = frame
                        self.streams[stream_id]['last_processed'] = time.time()
                    else:
                        consecutive_failures += 1
                        print(f"Failed to read frame from {stream_id} (attempt {consecutive_failures})")
                        
                        if consecutive_failures >= max_failures:
                            print(f"Too many failures for {stream_id}, attempting reconnection...")
                            # Reconnect if stream is lost
                            cap.release()
                            time.sleep(2)  # Wait before reconnecting
                            
                            new_cap = cv2.VideoCapture(self.streams[stream_id]['url'])
                            new_cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                            new_cap.set(cv2.CAP_PROP_FPS, 10)
                            
                            # Test the new connection
                            test_ret, test_frame = new_cap.read()
                            if test_ret and test_frame is not None:
                                self.streams[stream_id]['cap'] = new_cap
                                consecutive_failures = 0
                                print(f"Successfully reconnected to {stream_id}")
                            else:
                                print(f"Failed to reconnect to {stream_id}")
                                new_cap.release()
                                time.sleep(5)  # Wait longer before next attempt
                        else:
                            time.sleep(0.1)  # Short wait before retry
                else:
                    time.sleep(1)
            except Exception as e:
                print(f"Error processing stream {stream_id}: {e}")
                consecutive_failures += 1
                time.sleep(1)
    
    def get_latest_frame(self, stream_id: str):
        """Get the latest frame from a stream"""
        with self.lock:
            if stream_id in self.streams and self.streams[stream_id]['last_frame'] is not None:
                return self.streams[stream_id]['last_frame'].copy()
        return None
    
    def is_stream_active(self, stream_id: str):
        """Check if stream is active"""
        with self.lock:
            return stream_id in self.streams and self.streams[stream_id]['active']
    
    def get_stream_status(self, stream_id: str):
        """Get stream status information"""
        with self.lock:
            if stream_id not in self.streams:
                return None
            
            stream = self.streams[stream_id]
            return {
                'active': stream['active'],
                'last_processed': stream['last_processed'],
                'has_frame': stream['last_frame'] is not None
            }

# Global RTSP manager instance
rtsp_manager = RTSPStreamManager()

# Import automated RTSP processor
try:
    from automated_rtsp import start_automated_rtsp, stop_automated_rtsp, get_automated_status, get_automated_frame
    AUTOMATED_RTSP_AVAILABLE = True
except ImportError:
    AUTOMATED_RTSP_AVAILABLE = False
    print("⚠️ Automated RTSP not available - install required dependencies")


# Helper: Save face encoding (optimized)
def get_face_encoding(image_bytes):
    try:
        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        # Resize image for faster processing (max 800px width)
        height, width = img.shape[:2]
        if width > 800:
            scale = 800 / width
            new_width = 800
            new_height = int(height * scale)
            img = cv2.resize(img, (new_width, new_height))
        
        rgb_img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        
        # Use smaller model for faster encoding
        face_locations = face_recognition.face_locations(rgb_img, model="hog")  # Faster than CNN
        encodings = face_recognition.face_encodings(rgb_img, face_locations)
        
        if encodings:
            return encodings[0].tolist()
        return None
    except Exception as e:
        print(f"Face encoding error: {e}")
        return None

@app.get("/")
def health_check():
    """Health check endpoint"""
    try:
        # Test database connection
        client.admin.command('ping')
        return {
            "status": "healthy",
            "message": "Face Recognition Attendance System API is running",
            "database": "connected",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "status": "unhealthy",
                "message": "Database connection failed",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
        )

@app.get("/test")
def test_endpoint():
    """Simple test endpoint"""
    return {"message": "API is working!", "timestamp": datetime.now().isoformat()}

@app.get("/debug/students")
def debug_students():
    """Debug endpoint to check students in database"""
    try:
        students = list(students_col.find({}, {"face_encoding": 0}))
        for s in students:
            s["_id"] = str(s["_id"])
        
        return {
            "total_students": len(students),
            "students": students,
            "database": "face_reco",
            "collection": "students"
        }
    except Exception as e:
        return {"error": str(e), "database": "face_reco", "collection": "students"}

@app.post("/students")
def add_student(
    name: str = Form(...),
    roll: str = Form(...),
    specialization: str = Form(...),
    department: str = Form(...),
    section: str = Form(...),
    batch: str = Form(...),
    phone: str = Form(...),   # ✅ New field for phone with country code
    photo: UploadFile = File(...)
):
    try:
        # Validate required fields
        if not all([name, roll, specialization, department, section, batch, phone]):
            return JSONResponse(
                status_code=400,
                content={"error": "All fields are required."}
            )

        # Check for duplicate roll or name
        existing_roll = students_col.find_one({"roll": roll})
        existing_name = students_col.find_one({"name": name})
        
        if existing_roll:
            return JSONResponse(
                status_code=400,
                content={"error": f"Student with roll number '{roll}' already exists."}
            )
        
        if existing_name:
            return JSONResponse(
                status_code=400,
                content={"error": f"Student with name '{name}' already exists."}
            )

        # Validate phone number format (+countrycodexxxxxxxx)
        import re
        if not re.match(r"^\+\d{10,15}$", phone):
            return JSONResponse(status_code=400, content={"error": "Invalid phone number format. Use +919876543210 style."})

        # Validate photo file
        if not photo or photo.filename == "":
            return JSONResponse(status_code=400, content={"error": "Photo is required."})

        image_bytes = photo.file.read()
        if len(image_bytes) == 0:
            return JSONResponse(status_code=400, content={"error": "Photo file is empty."})

        # Check file size (max 5MB)
        if len(image_bytes) > 5 * 1024 * 1024:
            return JSONResponse(status_code=400, content={"error": "Photo file is too large. Maximum size is 5MB."})

        print(f"Processing face encoding for {name}...")
        encoding = get_face_encoding(image_bytes)
        if encoding is None:
            return JSONResponse(status_code=400, content={"error": "No face detected in the photo. Please ensure the photo contains a clear face."})

        # Store image as base64 string (optimized)
        import base64
        # Compress image before base64 encoding
        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        # Resize for storage (max 400px width)
        height, width = img.shape[:2]
        if width > 400:
            scale = 400 / width
            new_width = 400
            new_height = int(height * scale)
            img = cv2.resize(img, (new_width, new_height))
        
        # Encode as JPEG with compression
        _, buffer = cv2.imencode('.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, 85])
        image_b64 = base64.b64encode(buffer).decode('utf-8')

        student = {
            "name": name,
            "roll": roll,
            "specialization": specialization,
            "department": department,
            "section": section,
            "batch": batch,
            "phone": phone,   # ✅ Save phone
            "face_encoding": encoding,
            "photo_b64": image_b64
        }

        print(f"Inserting student {name} into database...")
        result = students_col.insert_one(student)
        print(f"Student {name} added successfully with ID: {result.inserted_id}")
        return {"message": "Student added successfully.", "id": str(result.inserted_id)}
    
    except Exception as e:
        print(f"Error adding student: {e}")
        return JSONResponse(
            status_code=500,
            content={"error": f"Internal server error: {str(e)}"}
        )



@app.get("/students")
def list_students():
    students = list(students_col.find({}, {"face_encoding": 0}))
    for s in students:
        s["_id"] = str(s["_id"])
    return students

@app.post("/mark_attendance")
def mark_attendance(photo: UploadFile = File(...)):
    image_bytes = photo.file.read()
    encoding = get_face_encoding(image_bytes)
    if encoding is None:
        return JSONResponse(status_code=400, content={"error": "No face detected in the photo."})
    students = list(students_col.find())
    encoding_np = np.array(encoding)
    now = datetime.now()
    hour_start = now.replace(minute=0, second=0, microsecond=0)
    hour_end = hour_start + timedelta(hours=1)
    for student in students:
        known_encoding = np.array(student["face_encoding"])
        matches = face_recognition.compare_faces([known_encoding], encoding_np, tolerance=0.25)
        if matches[0]:
            # Check for existing attendance in this hour
            exists = attendance_col.find_one({
                "roll": student["roll"],
                "timestamp": {"$gte": hour_start, "$lt": hour_end}
            })
            if not exists:
                attendance_col.insert_one({
                    "roll": student["roll"],
                    "name": student["name"],
                    "timestamp": now
                })
                return {"message": f"Attendance marked for {student['name']} ({student['roll']})"}
            else:
                return {"message": f"Attendance already marked for {student['name']} ({student['roll']}) this hour."}
    return JSONResponse(status_code=404, content={"error": "Face not recognized."})

@app.post("/mark_attendance_batch")
async def mark_attendance_batch(request: Request):
    """
    Mark attendance for multiple faces (batch mode).
    """
    try:
        data = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"error": "Invalid JSON."})

    encodings = data.get("encodings", [])
    if not isinstance(encodings, list) or not encodings:
        return JSONResponse(status_code=400, content={"error": "No encodings provided."})

    students = list(students_col.find())
    recognized = []
    now = datetime.now()
    hour_start = now.replace(minute=0, second=0, microsecond=0)
    hour_end = hour_start + timedelta(hours=1)

    # EXTREMELY strict tolerance - only exact matches
    tolerance = 0.25  # Even stricter - only very high confidence matches
    confidence_threshold = 0.75  # Higher confidence required (75%+)

    for encoding in encodings:
        encoding_np = np.array(encoding)
        best_match = None
        best_distance = float('inf')
        best_confidence = 0
        
        # Find the best match among all students
        for student in students:
            known_encoding = np.array(student["face_encoding"])
            try:
                # Calculate face distance and confidence
                distance = face_recognition.face_distance([known_encoding], encoding_np)[0]
                confidence = (1 - distance) * 100  # Convert to percentage
                
                # Only consider if both distance and confidence meet strict criteria
                if distance < best_distance and distance <= tolerance and confidence >= confidence_threshold:
                    best_distance = distance
                    best_confidence = confidence
                    best_match = student
            except Exception as e:
                # Skip invalid encodings
                continue
        
        if best_match:
            print(f"✅ Face MATCHED: {best_match['name']} ({best_match['roll']}) - Distance: {best_distance:.3f}, Confidence: {best_confidence:.1f}%")
            # Always add to recognized list (even if already marked in DB)
            if best_match["roll"] not in [r["roll"] for r in recognized]:
                recognized.append({
                    "roll": best_match["roll"],
                    "name": best_match["name"],
                    "confidence": best_confidence
                })

            # Only insert if not already in DB
            exists = attendance_col.find_one({
                "roll": best_match["roll"],
                "timestamp": {"$gte": hour_start, "$lt": hour_end}
            })
            if not exists:
                attendance_col.insert_one({
                    "roll": best_match["roll"],
                    "name": best_match["name"],
                    "timestamp": now,
                    "confidence": best_confidence
                })
        else:
            print(f"❌ Face REJECTED: No registered student match (best distance: {best_distance:.3f}, tolerance: {tolerance}, confidence threshold: {confidence_threshold}%)")

    if recognized:
        return {"recognized": recognized}
    return JSONResponse(status_code=404, content={"error": "No recognized faces."})

@app.post("/process_media_attendance")
async def process_media_attendance(image: UploadFile, custom_time: str = Query(None)):
    try:
        print(f"Processing media attendance with custom_time: {custom_time}")
        # Read and process the uploaded image
        contents = await image.read()
        nparr = np.frombuffer(contents, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is None:
            print("Invalid image file provided")
            return JSONResponse(status_code=400, content={"error": "Invalid image file"})
        
        # Convert BGR to RGB
        rgb_img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        
        # Detect faces in the image
        # Try with a small upsample for better detection on smaller faces
        face_locations = face_recognition.face_locations(rgb_img, number_of_times_to_upsample=1)
        face_encodings = face_recognition.face_encodings(rgb_img, face_locations)
        
        print(f"Detected {len(face_encodings)} faces in the image")
        
        if not face_encodings:
            return JSONResponse(status_code=200, content={"recognized": [], "message": "No faces detected in the image"})
        
        # Get all students from database
        students = list(students_col.find())
        if not students:
            print("No students registered in database")
            return JSONResponse(status_code=200, content={"recognized": [], "message": "No students registered"})
        
        # Parse custom time if provided
        if custom_time:
            try:
                custom_datetime = datetime.fromisoformat(custom_time.replace('T', ' '))
                now = custom_datetime
                print(f"Using custom time: {now}")
            except ValueError:
                print(f"Invalid custom time format: {custom_time}")
                return JSONResponse(status_code=400, content={"error": "Invalid custom time format"})
        else:
            now = datetime.now()
            print(f"Using current time: {now}")
        
        # Calculate hour boundaries for attendance
        hour_start = now.replace(minute=0, second=0, microsecond=0)
        hour_end = hour_start + timedelta(hours=1)
        
        print(f"Checking attendance for hour: {hour_start} to {hour_end}")
        
        recognized = []
        
        # Compare each detected face with registered students
        for i, encoding in enumerate(face_encodings):
            encoding_np = np.array(encoding)

            # EXTREMELY strict tolerance - only exact matches
            tolerance = 0.25  # Even stricter - only very high confidence matches
            confidence_threshold = 0.75  # Higher confidence required (75%+)
            best_match = None
            best_distance = float('inf')
            best_confidence = 0
            
            print(f"Processing face {i}...")

            for student in students:
                known_encoding = np.array(student["face_encoding"])
                try:
                    distance = face_recognition.face_distance([known_encoding], encoding_np)[0]
                    confidence = (1 - distance) * 100  # Convert to percentage
                    print(f"  Distance to {student['name']} ({student['roll']}): {distance:.3f} (confidence: {confidence:.1f}%)")
                except Exception as e:
                    print(f"  Error calculating distance to {student['name']}: {e}")
                    continue
                
                # Only consider if both distance and confidence meet strict criteria
                if distance < best_distance and distance <= tolerance and confidence >= confidence_threshold:
                    best_distance = distance
                    best_confidence = confidence
                    best_match = student

            if best_match is not None:
                print(f"✅ Face {i} MATCHED: {best_match['name']} ({best_match['roll']}) - Distance: {best_distance:.3f}, Confidence: {best_confidence:.1f}%")
                
                # Double-check: Only mark attendance if confidence is very high
                if best_confidence >= 75.0:  # Extra strict check
                    exists = attendance_col.find_one({
                        "roll": best_match["roll"],
                        "timestamp": {"$gte": hour_start, "$lt": hour_end}
                    })

                    if not exists:
                        attendance_record = {
                            "roll": best_match["roll"],
                            "name": best_match["name"],
                            "timestamp": now,
                            "confidence": best_confidence,
                            "face_detected": True  # Mark that this was from actual face detection
                        }
                        result = attendance_col.insert_one(attendance_record)
                        print(f"✅ Attendance marked for {best_match['name']} with ID: {result.inserted_id}")
                    else:
                        print(f"⚠️ Attendance already exists for {best_match['name']} this hour")

                    # Add to recognized list (reporting)
                    recognized.append({
                        "roll": best_match["roll"],
                        "name": best_match["name"],
                        "confidence": best_confidence
                    })
                else:
                    print(f"❌ Face {i} REJECTED: Confidence too low ({best_confidence:.1f}% < 75%)")
            else:
                print(f"❌ Face {i} REJECTED: No registered student match (best distance: {best_distance:.3f}, tolerance: {tolerance}, confidence threshold: {confidence_threshold}%)")
        
        print(f"Media processing complete. Recognized: {len(recognized)} students")
        return JSONResponse(status_code=200, content={
            "recognized": recognized,
            "total_faces_detected": len(face_encodings),
            "attendance_marked": len(recognized)
        })
        
    except Exception as e:
        print(f"Error in media attendance processing: {e}")
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.get("/attendance")
def get_attendance():
    records = list(attendance_col.find())
    for r in records:
        r["_id"] = str(r["_id"])
        r["timestamp"] = r["timestamp"].strftime("%Y-%m-%d %H:%M:%S")
    return records

@app.get("/attendance_by_hour")
def attendance_by_hour(
    hour: str = Query(..., description="Hour in format HH:00 (24h, e.g. 09:00)"),
    date: str = Query(None, description="Date in format YYYY-MM-DD (optional, defaults to today)")
):
    try:
        if date:
            day = datetime.strptime(date, "%Y-%m-%d").date()
        else:
            day = datetime.now().date()
        start_time = datetime.strptime(f"{day} {hour}", "%Y-%m-%d %H:%M")
    except Exception:
        return JSONResponse(status_code=400, content={"error": "Invalid date or hour format. Use YYYY-MM-DD and HH:00 (24h)"})

    end_time = start_time + timedelta(hours=1)

    students = list(students_col.find())
    roll_to_student = {s["roll"]: s for s in students}

    records = list(attendance_col.find({
        "timestamp": {"$gte": start_time, "$lt": end_time}
    }))
    # Handle both roll-based and name-based attendance records
    present_rolls = {r.get("roll") for r in records if r.get("roll")}
    present_names = {r.get("name") for r in records if r.get("name") and not r.get("roll")}

    present, absent = [], []

    # Add students marked by roll
    for r in present_rolls:
        s = roll_to_student.get(r)
        if s:
            present.append({
                "roll": s["roll"],
                "name": s["name"],
                "photo_b64": s.get("photo_b64", None)
            })
            # ✅ Send WhatsApp "Present" (only if phone exists)
            if s.get("phone"):
                send_whatsapp_message(
                    s["phone"],
                    f"Hello {s['name']} ({s['roll']}), your attendance for {hour} is marked as ✅ Present."
                )
        else:
            print(f"Warning: Student with roll {r} not found in students collection")
    
    # Add students marked by name (from screenshot automation)
    name_to_student = {s["name"]: s for s in students}
    for name in present_names:
        s = name_to_student.get(name)
        if s and s["roll"] not in present_rolls:  # Avoid duplicates
            present.append({
                "roll": s["roll"],
                "name": s["name"],
                "photo_b64": s.get("photo_b64", None)
            })
            present_rolls.add(s["roll"])  # Mark as present to avoid marking absent

    for s in students:
        if s["roll"] not in present_rolls:
            absent.append({
                "roll": s["roll"],
                "name": s["name"],
                "photo_b64": s.get("photo_b64", None)
            })
            # ✅ Send WhatsApp "Absent" (only if phone exists)
            if s.get("phone"):
                send_whatsapp_message(
                    s["phone"],
                    f"Hello {s['name']} ({s['roll']}), your attendance for {hour} is marked as ❌ Absent."
                )

    return {"present": present, "absent": absent}


@app.get("/students_full")
def get_students_full():
    students = list(students_col.find())
    for s in students:
        s["_id"] = str(s["_id"])
    return students

@app.put("/students/{student_id}")
def update_student(student_id: str, data: dict = Body(...)):
    # Allow updating all student fields except face_encoding and photo_b64
    allowed_fields = ["name", "roll", "specialization", "department", "section", "batch", "phone"]
    update_fields = {k: v for k, v in data.items() if k in allowed_fields}
    if not update_fields:
        return JSONResponse(status_code=400, content={"error": "No valid fields to update."})
    
    # Validate phone number format if phone is being updated
    if "phone" in update_fields:
        import re
        if not re.match(r"^\+\d{10,15}$", update_fields["phone"]):
            return JSONResponse(status_code=400, content={"error": "Invalid phone number format. Use +919876543210 style."})
    
    result = students_col.update_one({"_id": ObjectId(student_id)}, {"$set": update_fields})
    if result.matched_count == 0:
        return JSONResponse(status_code=404, content={"error": "Student not found."})
    return {"message": "Student updated."}

@app.delete("/students/{student_id}")
def delete_student(student_id: str):
    result = students_col.delete_one({"_id": ObjectId(student_id)})
    if result.deleted_count == 0:
        return JSONResponse(status_code=404, content={"error": "Student not found."})
    return {"message": "Student deleted."}

@app.delete("/attendance/clear_hour")
def clear_attendance_hour(
    hour: str = Query(..., description="Hour in format HH:00 (24h, e.g. 09:00)"),
    date: str = Query(None, description="Date in format YYYY-MM-DD (optional, defaults to today)")
):
    """Clear all attendance records for a specific hour - useful for fixing incorrect attendance"""
    try:
        if date:
            day = datetime.strptime(date, "%Y-%m-%d").date()
        else:
            day = datetime.now().date()
        start_time = datetime.strptime(f"{day} {hour}", "%Y-%m-%d %H:%M")
    except Exception:
        return JSONResponse(status_code=400, content={"error": "Invalid date or hour format. Use YYYY-MM-DD and HH:00 (24h)"})

    end_time = start_time + timedelta(hours=1)
    
    # Delete all attendance records for this hour
    result = attendance_col.delete_many({
        "timestamp": {"$gte": start_time, "$lt": end_time}
    })
    
    return {
        "message": f"Cleared {result.deleted_count} attendance records for {day} {hour}",
        "deleted_count": result.deleted_count
    } 

# Staff collection
staffs_col = db["staffs"]

@app.post("/signup_staff")
def signup_staff(
    name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    specialization: str = Form(...),
    department: str = Form(...),
    section: str = Form(...),
    batch: str = Form(...)
):
    # Check duplicate email
    if staffs_col.find_one({"email": email}):
        return JSONResponse(status_code=400, content={"detail": "Email already registered."})

    staff = {
        "name": name,
        "email": email,
        "password": password,  # ⚠️ plain text for now (hash later!)
        "specialization": specialization,
        "department": department,
        "section": section,
        "batch": batch
    }

    staffs_col.insert_one(staff)
    return {"message": "Staff registered successfully."}


@app.post("/login_staff")
def login_staff(email: str = Form(...), password: str = Form(...)):
    staff = staffs_col.find_one({"email": email, "password": password})
    if not staff:
        return JSONResponse(status_code=401, content={"detail": "Invalid email or password."})

    # Return staff details (for frontend filters)
    return {
        "message": "Login successful",
        "name": staff["name"],
        "email": staff["email"],
        "specialization": staff["specialization"],
        "department": staff["department"],
        "section": staff["section"],
        "batch": staff["batch"]
    }

@app.post("/forgot_password")
def forgot_password(email: str = Form(...)):
    """Reset password for staff - simple implementation"""
    print(f"Looking for email: {email}")
    staff = staffs_col.find_one({"email": email})
    print(f"Found staff: {staff}")
    if not staff:
        return JSONResponse(status_code=404, content={"detail": "Email not found."})
    
    # For now, return success (in production, send reset link via email)
    return {"message": "Password reset instructions sent to your email."}

@app.post("/reset_password")
def reset_password(email: str = Form(...), new_password: str = Form(...)):
    """Update password for staff"""
    print(f"Resetting password for email: {email}")
    staff = staffs_col.find_one({"email": email})
    print(f"Found staff for reset: {staff}")
    if not staff:
        return JSONResponse(status_code=404, content={"detail": "Email not found."})
    
    # Update password
    result = staffs_col.update_one(
        {"email": email}, 
        {"$set": {"password": new_password}}
    )
    print(f"Update result: {result.modified_count} documents modified")
    
    return {"message": "Password updated successfully."}

@app.get("/staff_emails")
def get_staff_emails():
    """Debug endpoint to see all staff emails"""
    staffs = list(staffs_col.find({}, {"email": 1, "name": 1}))
    return {"staffs": staffs}

# RTSP Stream Endpoints
@app.post("/rtsp/connect")
async def connect_rtsp_stream(request: Request):
    """Connect to an RTSP stream"""
    try:
        # Try to get parameters from form data first, then query parameters
        try:
            form_data = await request.form()
            rtsp_url = form_data.get("rtsp_url")
            stream_id = form_data.get("stream_id", "default")
        except:
            # Fallback to query parameters
            rtsp_url = request.query_params.get("rtsp_url")
            stream_id = request.query_params.get("stream_id", "default")
        
        if not rtsp_url:
            return JSONResponse(
                status_code=400, 
                content={"error": "rtsp_url parameter is required"}
            )
        
        rtsp_manager.add_stream(stream_id, rtsp_url)
        success = rtsp_manager.start_stream(stream_id)
        
        if success:
            return {"message": f"RTSP stream connected successfully", "stream_id": stream_id}
        else:
            return JSONResponse(
                status_code=400, 
                content={"error": "Failed to connect to RTSP stream. Check URL and network connectivity."}
            )
    except Exception as e:
        return JSONResponse(
            status_code=500, 
            content={"error": f"Error connecting to stream: {str(e)}"}
        )

@app.post("/rtsp/disconnect")
async def disconnect_rtsp_stream(request: Request):
    """Disconnect from an RTSP stream"""
    try:
        # Try to get parameters from form data first, then query parameters
        try:
            form_data = await request.form()
            stream_id = form_data.get("stream_id", "default")
        except:
            # Fallback to query parameters
            stream_id = request.query_params.get("stream_id", "default")
        
        rtsp_manager.stop_stream(stream_id)
        return {"message": f"RTSP stream {stream_id} disconnected"}
    except Exception as e:
        return JSONResponse(
            status_code=500, 
            content={"error": f"Error disconnecting stream: {str(e)}"}
        )

@app.get("/rtsp/status/{stream_id}")
def get_rtsp_status(stream_id: str):
    """Get RTSP stream status"""
    status = rtsp_manager.get_stream_status(stream_id)
    if status is None:
        return JSONResponse(
            status_code=404, 
            content={"error": f"Stream {stream_id} not found"}
        )
    return status

@app.get("/rtsp/frame/{stream_id}")
def get_rtsp_frame(stream_id: str):
    """Get latest frame from RTSP stream as base64"""
    try:
        frame = rtsp_manager.get_latest_frame(stream_id)
        if frame is None:
            return JSONResponse(
                status_code=404, 
                content={"error": "No frame available from stream"}
            )
        
        # Encode frame as JPEG
        _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
        frame_b64 = base64.b64encode(buffer).decode('utf-8')
        
        return {"frame": frame_b64, "timestamp": time.time()}
    except Exception as e:
        return JSONResponse(
            status_code=500, 
            content={"error": f"Error getting frame: {str(e)}"}
        )

@app.get("/rtsp/stream/{stream_id}")
def stream_rtsp_feed(stream_id: str):
    """Stream RTSP feed as MJPEG"""
    def generate_frames():
        while rtsp_manager.is_stream_active(stream_id):
            frame = rtsp_manager.get_latest_frame(stream_id)
            if frame is not None:
                _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
                frame_bytes = buffer.tobytes()
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
            time.sleep(0.1)  # 10 FPS
    
    return StreamingResponse(generate_frames(), media_type="multipart/x-mixed-replace; boundary=frame")

@app.post("/rtsp/mark_attendance")
async def mark_attendance_from_rtsp(request: Request):
    """Mark attendance using latest frame from RTSP stream"""
    try:
        # Get stream_id from request
        try:
            form_data = await request.form()
            stream_id = form_data.get("stream_id", "default")
        except:
            stream_id = request.query_params.get("stream_id", "default")
        
        frame = rtsp_manager.get_latest_frame(stream_id)
        if frame is None:
            return JSONResponse(
                status_code=400, 
                content={"error": "No frame available from RTSP stream"}
            )
        
        # Convert frame to bytes for face encoding
        _, buffer = cv2.imencode('.jpg', frame)
        image_bytes = buffer.tobytes()
        
        # Use existing face recognition logic
        encoding = get_face_encoding(image_bytes)
        if encoding is None:
            return JSONResponse(status_code=400, content={"error": "No face detected in the frame."})
        
        students = list(students_col.find())
        encoding_np = np.array(encoding)
        now = datetime.now()
        hour_start = now.replace(minute=0, second=0, microsecond=0)
        hour_end = hour_start + timedelta(hours=1)
        
        for student in students:
            known_encoding = np.array(student["face_encoding"])
            matches = face_recognition.compare_faces([known_encoding], encoding_np, tolerance=0.25)
            if matches[0]:
                # Check for existing attendance in this hour
                exists = attendance_col.find_one({
                    "roll": student["roll"],
                    "timestamp": {"$gte": hour_start, "$lt": hour_end}
                })
                if not exists:
                    attendance_col.insert_one({
                        "roll": student["roll"],
                        "name": student["name"],
                        "timestamp": now,
                        "source": "rtsp_stream"
                    })
                    return {"message": f"Attendance marked for {student['name']} ({student['roll']}) from RTSP stream"}
                else:
                    return {"message": f"Attendance already marked for {student['name']} ({student['roll']}) this hour."}
        
        return JSONResponse(status_code=404, content={"error": "Face not recognized in RTSP stream."})
    
    except Exception as e:
        return JSONResponse(
            status_code=500, 
            content={"error": f"Error processing RTSP attendance: {str(e)}"}
        )

@app.post("/rtsp/mark_attendance_batch")
async def mark_attendance_batch_from_rtsp(request: Request):
    """Mark attendance for multiple faces from RTSP stream"""
    try:
        # Get stream_id from request
        try:
            form_data = await request.form()
            stream_id = form_data.get("stream_id", "default")
        except:
            stream_id = request.query_params.get("stream_id", "default")
        
        frame = rtsp_manager.get_latest_frame(stream_id)
        if frame is None:
            return JSONResponse(
                status_code=400, 
                content={"error": "No frame available from RTSP stream"}
            )
        
        # Convert frame to RGB for face detection
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Detect faces in the frame
        face_locations = face_recognition.face_locations(rgb_frame, model="hog")
        face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
        
        if not face_encodings:
            return JSONResponse(status_code=200, content={"recognized": [], "message": "No faces detected in RTSP stream"})
        
        students = list(students_col.find())
        recognized = []
        now = datetime.now()
        hour_start = now.replace(minute=0, second=0, microsecond=0)
        hour_end = hour_start + timedelta(hours=1)
        
        # Process each detected face
        for encoding in face_encodings:
            encoding_np = np.array(encoding)
            best_match = None
            best_distance = float('inf')
            best_confidence = 0
            
            # Find the best match among all students
            for student in students:
                known_encoding = np.array(student["face_encoding"])
                try:
                    distance = face_recognition.face_distance([known_encoding], encoding_np)[0]
                    confidence = (1 - distance) * 100
                    
                    if distance < best_distance and distance <= 0.25 and confidence >= 75:
                        best_distance = distance
                        best_confidence = confidence
                        best_match = student
                except Exception:
                    continue
            
            if best_match:
                # Check if already marked this hour
                exists = attendance_col.find_one({
                    "roll": best_match["roll"],
                    "timestamp": {"$gte": hour_start, "$lt": hour_end}
                })
                
                if not exists:
                    attendance_col.insert_one({
                        "roll": best_match["roll"],
                        "name": best_match["name"],
                        "timestamp": now,
                        "confidence": best_confidence,
                        "source": "rtsp_stream"
                    })
                
                # Add to recognized list
                if best_match["roll"] not in [r["roll"] for r in recognized]:
                    recognized.append({
                        "roll": best_match["roll"],
                        "name": best_match["name"],
                        "confidence": best_confidence
                    })
        
        if recognized:
            return {"recognized": recognized, "source": "rtsp_stream"}
        return JSONResponse(status_code=404, content={"error": "No recognized faces in RTSP stream."})
    
    except Exception as e:
        return JSONResponse(
            status_code=500, 
            content={"error": f"Error processing RTSP batch attendance: {str(e)}"}
        )

# Automated RTSP Endpoints
@app.post("/rtsp/start_automated")
async def start_automated_rtsp_endpoint(
    rtsp_url: str = Query(None),
    stream_id: str = Query("automated")
):
    """Start automated RTSP processing"""
    print(f"🚀 Received request to start automated RTSP")
    print(f"   RTSP URL: {rtsp_url}")
    print(f"   Stream ID: {stream_id}")
    
    if not AUTOMATED_RTSP_AVAILABLE:
        print("❌ Automated RTSP not available")
        return JSONResponse(
            status_code=503,
            content={"error": "Automated RTSP processing not available. Install required dependencies."}
        )
    
    try:
        if not rtsp_url:
            print("❌ No RTSP URL provided")
            return JSONResponse(
                status_code=400,
                content={"error": "rtsp_url parameter is required"}
            )
        
        print(f"🚀 Starting automated RTSP for {stream_id}: {rtsp_url}")
        success = start_automated_rtsp(rtsp_url, stream_id)
        
        if success:
            print(f"✅ Automated RTSP started successfully")
            return {
                "message": "Automated RTSP processing started successfully",
                "stream_id": stream_id,
                "rtsp_url": rtsp_url
            }
        else:
            print(f"❌ Failed to start automated RTSP")
            return JSONResponse(
                status_code=400,
                content={"error": "Failed to start automated processing"}
            )
    
    except Exception as e:
        print(f"❌ Error starting automated RTSP: {str(e)}")
        import traceback
        traceback.print_exc()
        return JSONResponse(
            status_code=500,
            content={"error": f"Error starting automated processing: {str(e)}"}
        )

@app.post("/rtsp/stop_automated")
def stop_automated_rtsp_endpoint():
    """Stop automated RTSP processing"""
    if not AUTOMATED_RTSP_AVAILABLE:
        return JSONResponse(
            status_code=503,
            content={"error": "Automated RTSP processing not available"}
        )
    
    try:
        success = stop_automated_rtsp()
        if success:
            return {"message": "Automated RTSP processing stopped successfully"}
        else:
            return JSONResponse(
                status_code=400,
                content={"error": "No automated processing was running"}
            )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": f"Error stopping automated processing: {str(e)}"}
        )

@app.get("/rtsp/automated_status")
def get_automated_rtsp_status():
    """Get automated RTSP processing status"""
    if not AUTOMATED_RTSP_AVAILABLE:
        return JSONResponse(
            status_code=503,
            content={"error": "Automated RTSP processing not available"}
        )
    
    try:
        status = get_automated_status()
        if status:
            return status
        else:
            return JSONResponse(
                status_code=404,
                content={"error": "No automated processing running"}
            )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": f"Error getting status: {str(e)}"}
        )

@app.get("/rtsp/automated_frame")
def get_automated_rtsp_frame():
    """Get latest frame from automated processing"""
    if not AUTOMATED_RTSP_AVAILABLE:
        return JSONResponse(
            status_code=503,
            content={"error": "Automated RTSP processing not available"}
        )
    
    try:
        frame = get_automated_frame()
        if frame is not None:
            # Encode frame as JPEG
            _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
            frame_b64 = base64.b64encode(buffer).decode('utf-8')
            
            return {"frame": frame_b64, "timestamp": time.time()}
        else:
            return JSONResponse(
                status_code=404,
                content={"error": "No frame available from automated processing"}
            )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": f"Error getting frame: {str(e)}"}
        )

# Screenshot Automation Endpoints
try:
    from screenshot_automation import (
        start_screenshot_automation,
        stop_screenshot_automation,
        get_screenshot_status,
        set_capture_region
    )
    SCREENSHOT_AUTOMATION_AVAILABLE = True
except ImportError as e:
    SCREENSHOT_AUTOMATION_AVAILABLE = False

@app.post("/screenshot/start")
async def start_screenshot_automation_endpoint(
    x: int = Query(None),
    y: int = Query(None),
    width: int = Query(None),
    height: int = Query(None)
):
    """Start screenshot-based automated attendance"""
    if not SCREENSHOT_AUTOMATION_AVAILABLE:
        return JSONResponse(
            status_code=503,
            content={"error": "Screenshot automation not available. Install required dependencies."}
        )
    
    try:
        # Set capture region if provided
        region = None
        if all([x is not None, y is not None, width is not None, height is not None]):
            region = (x, y, width, height)
        
        success = start_screenshot_automation(region)
        
        if success:
            return {
                "message": "Automated attendance started successfully",
                "status": "running"
            }
        else:
            return JSONResponse(
                status_code=400,
                content={"error": "Automation is already running"}
            )
    
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": f"Error starting automation: {str(e)}"}
        )

@app.post("/screenshot/stop")
def stop_screenshot_automation_endpoint():
    """Stop automated attendance"""
    if not SCREENSHOT_AUTOMATION_AVAILABLE:
        return JSONResponse(
            status_code=503,
            content={"error": "Automation not available"}
        )
    
    try:
        success = stop_screenshot_automation()
        if success:
            return {"message": "Automated attendance stopped successfully"}
        else:
            return JSONResponse(
                status_code=400,
                content={"error": "No automation was running"}
            )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": f"Error stopping automation: {str(e)}"}
        )

@app.get("/screenshot/status")
def get_screenshot_automation_status():
    """Get screenshot automation status"""
    if not SCREENSHOT_AUTOMATION_AVAILABLE:
        return JSONResponse(
            status_code=503,
            content={"error": "Screenshot automation not available"}
        )
    
    try:
        status = get_screenshot_status()
        return status
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": f"Error getting status: {str(e)}"}
        )

# FastAPI startup block
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)