# RTSP Camera Integration for Smart Attendance System

This document explains how to use the Tapo C320WS IP camera with the Smart Attendance System for automated attendance marking.

## 🎯 Overview

The system now supports RTSP (Real-Time Streaming Protocol) cameras, allowing you to:
- Connect to IP cameras over WiFi
- Stream live video feeds
- Automatically detect and recognize faces
- Mark attendance in real-time
- Monitor attendance from remote locations

## 📋 Prerequisites

### Hardware Requirements
- Tapo C320WS IP Camera (or compatible RTSP camera)
- Stable WiFi network
- Computer running the Smart Attendance System

### Software Requirements
- Python 3.8+ with OpenCV support
- FastAPI backend running
- React frontend running
- MongoDB database

## 🔧 Camera Setup

### 1. Tapo C320WS Configuration

1. **Power on the camera** and connect to WiFi
2. **Access camera settings** via Tapo app or web interface
3. **Enable RTSP streaming**:
   - Go to Camera Settings → Advanced → RTSP
   - Enable RTSP service
   - Note the RTSP URL (usually: `rtsp://username:password@ip:port/stream1`)

### 2. Network Configuration

Ensure the camera and your computer are on the same network:
- Camera IP: `10.120.242.108` (as configured)
- RTSP URL: `rtsp://harikrishnan:harikrishnan@10.120.242.108/stream1`

## 🚀 Usage Instructions

### 1. Start the System

Run the startup script:
```bash
start_servers.bat
```

This will:
- Test RTSP camera connection
- Start the backend server
- Start the frontend server

### 2. Access RTSP Camera Feature

1. **Login** to the system as staff
2. **Navigate** to "RTSP Camera" in the menu
3. **Configure** camera settings:
   - Select camera preset (Classroom, Hallway, Outdoor)
   - Enter RTSP URL
   - Set Stream ID

### 3. Connect to Camera

1. **Click "Connect"** to establish connection
2. **Monitor** connection status
3. **View** live video feed
4. **Start** attendance marking

### 4. Attendance Marking Options

#### Manual Mode
- Click "Mark Attendance Now" to process current frame
- Useful for on-demand attendance marking

#### Auto Mode
- Click "Start Auto Mode" for continuous processing
- Automatically processes every 5 seconds
- Ideal for ongoing attendance monitoring

## ⚙️ Configuration Options

### Camera Presets

| Preset | Description | Auto Interval | Confidence |
|--------|-------------|---------------|------------|
| Classroom | Standard classroom setup | 3 seconds | 80% |
| Hallway | Wide area with multiple people | 2 seconds | 70% |
| Outdoor | Outdoor environment | 4 seconds | 75% |

### RTSP Settings

- **URL Format**: `rtsp://username:password@ip:port/stream1`
- **Stream ID**: Unique identifier for the stream
- **Processing Interval**: 5 seconds (configurable)
- **Frame Rate**: 10 FPS

## 🔍 Troubleshooting

### Connection Issues

1. **Check Network Connectivity**
   ```bash
   ping 10.120.242.108
   ```

2. **Test RTSP Connection**
   ```bash
   cd backend
   python test_rtsp.py
   ```

3. **Verify Camera Settings**
   - Ensure RTSP is enabled
   - Check username/password
   - Verify IP address

### Performance Issues

1. **Network Optimization**
   - Use 5GHz WiFi if available
   - Ensure stable connection
   - Close unnecessary applications

2. **Camera Positioning**
   - Mount at appropriate height
   - Ensure good lighting
   - Avoid backlighting
   - Clear view of faces

3. **System Optimization**
   - Close other video applications
   - Use wired connection if possible
   - Monitor system resources

## 📊 Features

### Real-time Processing
- Live video streaming
- Continuous face detection
- Automatic attendance marking
- Real-time status monitoring

### Smart Recognition
- High-confidence matching (75%+)
- Multiple face detection
- Duplicate prevention
- Error handling

### Monitoring & Control
- Connection status monitoring
- Stream health checks
- Manual and automatic modes
- Real-time feedback

## 🛡️ Security Considerations

### Network Security
- Use strong passwords for camera
- Enable camera security features
- Consider VPN for remote access
- Regular firmware updates

### Data Privacy
- Attendance data is stored locally
- No video recording by default
- Face encodings are encrypted
- Access control via staff login

## 📈 Performance Tips

### For Better Detection
1. **Lighting**: Ensure good, even lighting
2. **Positioning**: Mount camera at face level
3. **Distance**: 2-4 meters optimal range
4. **Stability**: Use stable mount

### For Better Performance
1. **Network**: Use wired connection if possible
2. **Bandwidth**: Ensure sufficient upload speed
3. **Processing**: Close other applications
4. **Monitoring**: Regular system health checks

## 🔧 Advanced Configuration

### Custom RTSP Settings
```javascript
// In rtspConfig.js
export const RTSP_CONFIG = {
  processing: {
    autoInterval: 3000,    // 3 seconds
    maxRetries: 3,
    timeout: 10000
  }
};
```

### Camera-Specific Settings
```javascript
// For different camera models
const cameraSettings = {
  tapo_c320ws: {
    url: 'rtsp://user:pass@ip:554/stream1',
    quality: { width: 640, height: 480 }
  }
};
```

## 📞 Support

### Common Issues
1. **"Connection Failed"**: Check network and credentials
2. **"No Frame Received"**: Verify RTSP URL and camera status
3. **"Poor Recognition"**: Improve lighting and positioning
4. **"System Slow"**: Check network bandwidth and system resources

### Getting Help
- Check system logs in backend console
- Test RTSP connection with test script
- Verify camera settings and network
- Contact system administrator

## 🎉 Success Indicators

When everything is working correctly, you should see:
- ✅ Green "Connected" status
- 📹 Live video feed displaying
- 🔄 Regular frame updates
- 👥 Successful face recognition
- 📊 Attendance records being created

The RTSP integration provides a powerful, automated solution for attendance management using IP cameras, making it perfect for classrooms, offices, and other environments where remote monitoring is needed.

