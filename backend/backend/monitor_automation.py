#!/usr/bin/env python3
"""
Monitor screenshot automation status
"""
import requests
import time
from pymongo import MongoClient

base_url = "http://127.0.0.1:8000"

# Connect to database
client = MongoClient("mongodb://localhost:27017/")
db = client["face_reco"]
attendance_col = db["attendance"]

print("=" * 60)
print("Screenshot Automation Monitor")
print("=" * 60)

# Get initial count
initial_count = attendance_col.count_documents({})
print(f"\n📊 Initial attendance records: {initial_count}")

# Check status
response = requests.get(f"{base_url}/screenshot/status")
if response.status_code == 200:
    status = response.json()
    print(f"✅ Automation status: {status}")
else:
    print(f"❌ Could not get status")
    exit(1)

if not status.get("is_running"):
    print("\n⚠️ Automation is not running!")
    print("Run: python stop_and_restart.py")
    exit(1)

print("\n🔍 Monitoring for new attendance records...")
print("   (Checking every 5 seconds)")
print("   Press Ctrl+C to stop\n")

try:
    while True:
        time.sleep(5)
        
        # Check for new records
        current_count = attendance_col.count_documents({})
        
        if current_count > initial_count:
            # Get new records
            new_records = list(attendance_col.find().sort("_id", -1).limit(current_count - initial_count))
            
            print(f"\n🎉 NEW ATTENDANCE MARKED!")
            for record in reversed(new_records):
                name = record.get("name", "Unknown")
                time_str = record.get("time", "N/A")
                confidence = record.get("confidence", 0)
                method = record.get("method", "unknown")
                
                print(f"   ✅ {name} - {time_str} ({confidence:.1f}%) [{method}]")
            
            initial_count = current_count
        else:
            print("   ⏳ Waiting... (no new records)")
            
except KeyboardInterrupt:
    print("\n\n⏹️ Monitoring stopped")
