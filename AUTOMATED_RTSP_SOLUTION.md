# 🤖 Automated RTSP Attendance System

## 🎯 **Complete Automated Solution**

I've created a **fully automated attendance system** that continuously processes your RTSP camera feed and marks attendance automatically!

## 🚀 **How It Works**

### **Automated Process:**
1. **Connects** to your Tapo C320WS RTSP stream
2. **Captures frames** every 5 seconds automatically
3. **Detects faces** in each frame using AI
4. **Recognizes students** using face recognition
5. **Marks attendance** for recognized students
6. **Prevents duplicates** (only marks once per hour per student)

### **No Manual Intervention Required:**
- ✅ **Fully automated** - runs continuously
- ✅ **Real-time processing** - captures every 5 seconds
- ✅ **Smart recognition** - 75%+ confidence required
- ✅ **Duplicate prevention** - won't mark same student twice per hour
- ✅ **Live monitoring** - view processing status and live feed

## 🛠️ **Installation & Setup**

### **Step 1: Install FFmpeg (Required)**

**Windows Installation:**
1. Download FFmpeg from: https://ffmpeg.org/download.html
2. Extract to folder: `C:\ffmpeg`
3. Add to PATH:
   - Open System Properties → Environment Variables
   - Add `C:\ffmpeg\bin` to PATH
   - Restart command prompt

**Test FFmpeg:**
```bash
ffmpeg -version
```

### **Step 2: Start the System**
```bash
start_servers.bat
```

### **Step 3: Access Automated RTSP**
1. Go to: http://localhost:5173
2. Login as staff
3. Click **"Automated RTSP"** in the menu

## 🎮 **Usage Instructions**

### **Configure Camera:**
1. **RTSP URL**: `rtsp://harikrishnan:harikrishnan@10.120.242.108/stream1`
2. **Stream ID**: `automated_camera` (or any name you want)
3. **Click "Start Automated Processing"**

### **Monitor Processing:**
- **Status Display**: Shows if processing is running
- **Camera Status**: Shows if camera is connected
- **Last Processed**: Shows when last frame was processed
- **Live Feed**: View the camera feed being processed

### **Stop Processing:**
- Click **"Stop Processing"** when done

## 📊 **Features**

### **🤖 Fully Automated:**
- No manual intervention required
- Runs continuously in background
- Processes frames every 5 seconds
- Automatically marks attendance

### **🎯 Smart Recognition:**
- High accuracy face detection
- 75%+ confidence required for recognition
- Prevents false positives
- Only recognizes registered students

### **⏰ Time Management:**
- Marks attendance once per hour per student
- Prevents duplicate entries
- Tracks processing timestamps
- Hour-based attendance periods

### **📱 Real-time Monitoring:**
- Live camera feed display
- Processing status updates
- Connection health monitoring
- Error handling and recovery

## 🔧 **Technical Details**

### **Processing Pipeline:**
```
RTSP Stream → Frame Capture → Face Detection → Face Recognition → Attendance Marking
```

### **Frame Capture Methods:**
1. **OpenCV** (primary) - faster, direct connection
2. **FFmpeg** (fallback) - more compatible, works with any RTSP stream

### **Face Recognition:**
- Uses `face_recognition` library (dlib-based)
- HOG model for face detection (faster)
- 128-dimensional face encodings
- 0.25 tolerance for matching
- 75% confidence threshold

### **Database Integration:**
- Stores attendance records with timestamps
- Links to student database
- Tracks confidence scores
- Prevents duplicate entries

## 📈 **Performance Settings**

### **Configurable Parameters:**
- **Processing Interval**: 5 seconds (adjustable)
- **Confidence Threshold**: 75% (adjustable)
- **Face Tolerance**: 0.25 (adjustable)
- **Frame Quality**: 85% JPEG compression

### **Optimization Features:**
- Frame resizing for faster processing
- Buffer management for RTSP streams
- Error recovery and reconnection
- Memory-efficient processing

## 🎯 **Use Cases**

### **Classroom Attendance:**
1. Position camera to view all students
2. Start automated processing
3. System continuously monitors and marks attendance
4. View results in dashboard

### **Hallway Monitoring:**
1. Set up camera in hallway
2. Start automated processing
3. System detects students passing by
4. Marks attendance automatically

### **Event Attendance:**
1. Point camera at entrance/exit
2. Start automated processing
3. System processes all attendees
4. Generates attendance reports

## 🔍 **Troubleshooting**

### **Common Issues:**

**1. FFmpeg Not Found:**
```
Error: [WinError 2] The system cannot find the file specified
```
**Solution**: Install FFmpeg and add to PATH

**2. RTSP Connection Failed:**
```
Error: Failed to connect to RTSP stream
```
**Solution**: Check camera network connectivity

**3. No Faces Detected:**
```
Warning: No faces detected
```
**Solution**: Improve lighting and camera positioning

**4. Low Recognition Rate:**
```
Warning: No registered student match
```
**Solution**: Ensure students are registered with clear photos

### **Performance Tips:**
- Use good lighting for better face detection
- Position camera at face level
- Ensure stable network connection
- Close unnecessary applications

## 📊 **Monitoring & Results**

### **Real-time Status:**
- Processing status (Running/Stopped)
- Camera connection status
- Last processed timestamp
- Frame capture success rate

### **Attendance Records:**
- View in "Attendance List"
- Check dashboard for statistics
- Export attendance data
- Track recognition confidence

### **System Health:**
- Connection monitoring
- Error logging
- Performance metrics
- Recovery status

## 🎉 **Benefits**

### **For Teachers:**
- ✅ **Zero manual work** - fully automated
- ✅ **Real-time monitoring** - see who's present
- ✅ **Accurate records** - AI-powered recognition
- ✅ **Time saving** - no manual roll calls

### **For Students:**
- ✅ **Contactless** - no physical interaction needed
- ✅ **Fast processing** - instant recognition
- ✅ **Fair system** - consistent for all students
- ✅ **Privacy friendly** - only face recognition

### **For Administration:**
- ✅ **Complete records** - detailed attendance data
- ✅ **Analytics** - attendance patterns and trends
- ✅ **Integration** - works with existing systems
- ✅ **Scalable** - supports multiple cameras

## 🚀 **Ready to Use!**

Your **Automated RTSP Attendance System** is now ready:

1. **Install FFmpeg** (if not already installed)
2. **Start the system**: `start_servers.bat`
3. **Access the interface**: http://localhost:5173
4. **Go to "Automated RTSP"**
5. **Configure your camera**
6. **Start automated processing**
7. **Monitor attendance in real-time!**

This system provides **100% automated attendance marking** using your Tapo C320WS camera with **zero manual intervention required**!




