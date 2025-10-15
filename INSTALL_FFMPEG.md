# 🎯 Install FFmpeg - Final Solution

## Why FFmpeg?

Your TP-Link Tapo C320WS camera has an issue with VLC's RTSP library:
- ✅ Authentication works
- ✅ Camera responds
- ❌ VLC's PLAY command fails with TP-Link cameras

**FFmpeg handles TP-Link cameras perfectly!**

---

## 📥 Quick Installation (5 minutes)

### Step 1: Download FFmpeg

**Option A: Direct Download (Recommended)**
1. Click this link: https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip
2. Download will start automatically (~80 MB)

**Option B: From Website**
1. Go to: https://www.gyan.dev/ffmpeg/builds/
2. Download: `ffmpeg-release-essentials.zip`

### Step 2: Extract FFmpeg

1. Find the downloaded `ffmpeg-release-essentials.zip` in your Downloads folder
2. Right-click → **Extract All**
3. Extract to: `C:\ffmpeg`
4. After extraction, you should have: `C:\ffmpeg\ffmpeg-7.x.x-essentials_build\bin\ffmpeg.exe`

### Step 3: Add to PATH (User Environment - No Admin Needed)

**Method 1: Using GUI (Easiest)**
1. Press `Windows Key`
2. Type: `environment`
3. Click: **"Edit environment variables for your account"** (NOT system variables)
4. In "User variables" section, find and select **"Path"**
5. Click **"Edit"**
6. Click **"New"**
7. Add: `C:\ffmpeg\ffmpeg-7.1-essentials_build\bin` (adjust version number if different)
8. Click **OK** on all windows

**Method 2: Using Command Line**
```cmd
setx PATH "%PATH%;C:\ffmpeg\ffmpeg-7.1-essentials_build\bin"
```

### Step 4: Verify Installation

**Close your current terminal** and open a **NEW** terminal, then run:
```cmd
ffmpeg -version
```

You should see:
```
ffmpeg version 7.x.x-essentials_build
```

### Step 5: Restart Backend

```cmd
cd C:\Users\330ha\Documents\project\Smart-Attendence-main\backend\backend
python -m uvicorn app:app --reload --host 127.0.0.1 --port 8000
```

### Step 6: Test Automated RTSP

1. Go to: http://localhost:5173
2. Click "Automated RTSP"
3. Click "Start Automated Processing"

**You should see:**
```
🔌 Connecting to RTSP stream: rtsp://...
   Trying VLC...
   ❌ VLC failed
   Trying OpenCV backends...
      CAP_FFMPEG...
      ✅ Connected successfully with CAP_FFMPEG!
✅ Started automated RTSP processing
```

---

## 🎉 Success!

Once FFmpeg is installed:
- ✅ OpenCV will use FFmpeg backend
- ✅ RTSP will work perfectly
- ✅ Automated attendance will start working
- ✅ Frames will be captured every 5 seconds
- ✅ Faces will be recognized automatically
- ✅ Attendance will be marked!

---

## 🔍 Troubleshooting

### "ffmpeg is not recognized"
- Make sure you closed and reopened the terminal after adding to PATH
- Verify the path is correct: `C:\ffmpeg\ffmpeg-7.x.x-essentials_build\bin`
- Check the actual folder name (version number might be different)

### Still not working?
Run this to test FFmpeg directly:
```cmd
ffmpeg -i "rtsp://harikrishnan:harikrishnan@10.218.116.108/stream1" -vframes 1 test.jpg
```

If this creates `test.jpg`, FFmpeg is working!

---

## ⏱️ Time Required

- Download: 2 minutes
- Extract: 1 minute  
- Add to PATH: 1 minute
- Test: 1 minute
- **Total: 5 minutes**

---

**Let's install FFmpeg and get your automated attendance working!** 🚀
