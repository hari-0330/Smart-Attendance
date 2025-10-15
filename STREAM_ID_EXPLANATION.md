# Stream ID Explanation

## What is Stream ID?

The `stream_id` is an **internal label** used by the Smart Attendance System to identify and manage different camera streams. It's **NOT** part of your actual RTSP URL.

## Real Example:

### Your RTSP URL (what VLC uses):
```
rtsp://harikrishnan:harikrishnan@10.120.242.108/stream1
```

### Stream ID (internal label):
```
tapo_camera
```

## Why do we need Stream ID?

### 1. **Multiple Camera Support**
If you have multiple cameras, you need different labels:

```javascript
// Camera 1
RTSP URL: rtsp://harikrishnan:harikrishnan@10.120.242.108/stream1
Stream ID: "classroom_cam"

// Camera 2  
RTSP URL: rtsp://harikrishnan:harikrishnan@10.120.242.109/stream1
Stream ID: "hallway_cam"

// Camera 3
RTSP URL: rtsp://harikrishnan:harikrishnan@10.120.242.110/stream1
Stream ID: "outdoor_cam"
```

### 2. **System Management**
The system uses Stream ID to:
- Track which camera is which
- Manage connections
- Process attendance from specific cameras
- Store attendance records with camera source

## How it works in the API:

```javascript
// Connect to camera
POST /rtsp/connect
{
  rtsp_url: "rtsp://harikrishnan:harikrishnan@10.120.242.108/stream1",
  stream_id: "tapo_camera"
}

// Get status of specific camera
GET /rtsp/status/tapo_camera

// Mark attendance from specific camera
POST /rtsp/mark_attendance_batch
{
  stream_id: "tapo_camera"
}
```

## Common Stream ID Examples:

```javascript
"tapo_camera"      // Default for Tapo camera
"main_camera"     // Main camera
"classroom_cam"   // Classroom camera
"hallway_cam"     // Hallway camera
"camera_1"        // Simple numbering
"entrance_cam"   // Entrance camera
"lab_camera"      // Lab camera
```

## You can use ANY name you want!

The Stream ID is just a label - you can use:
- `"my_camera"`
- `"tapo_c320ws"`
- `"classroom"`
- `"camera_1"`
- `"main"`

## Important Notes:

1. **Stream ID is NOT part of RTSP URL** - it's just an internal label
2. **Your RTSP URL stays the same** - `rtsp://harikrishnan:harikrishnan@10.120.242.108/stream1`
3. **Stream ID helps the system** manage multiple cameras
4. **You can change Stream ID** anytime without affecting the camera
5. **Each camera needs a unique Stream ID** if you have multiple cameras

## Quick Setup:

1. **RTSP URL**: `rtsp://harikrishnan:harikrishnan@10.120.242.108/stream1` (your actual camera URL)
2. **Stream ID**: `tapo_camera` (any label you want)
3. **Click Connect** - system will connect to your camera using the RTSP URL
4. **Start marking attendance** - system will process the video stream

The Stream ID is just a way for the system to keep track of which camera you're working with!

