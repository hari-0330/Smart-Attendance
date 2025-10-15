@echo off
echo Starting Smart Attendance System with RTSP Support...
echo.

echo Testing RTSP Camera Connection...
cd backend
python test_rtsp.py
cd ..

echo.
echo Starting Backend Server...
start "Backend Server" cmd /k "cd backend && python -m uvicorn app:app --reload --host 127.0.0.1 --port 8000"

echo Waiting 3 seconds for backend to start...
timeout /t 3 /nobreak > nul

echo Starting Frontend Server...
start "Frontend Server" cmd /k "cd frontend && npm run dev"

echo.
echo Both servers are starting...
echo Backend: http://localhost:8000
echo Frontend: http://localhost:5173
echo.
echo RTSP Camera Features:
echo - Connect to Tapo C320WS camera
echo - Live video streaming
echo - Automatic attendance marking
echo - Real-time face recognition
echo.
echo Press any key to exit...
pause > nul

