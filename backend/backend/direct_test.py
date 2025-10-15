#!/usr/bin/env python3
"""
Direct test - run automation without API
"""
import sys
sys.stdout.reconfigure(line_buffering=True)  # Force immediate output

from screenshot_automation import ScreenshotAutomation
import time

print("=" * 60)
print("Direct Screenshot Automation Test")
print("=" * 60)

automation = ScreenshotAutomation()

print("\n✅ Automation instance created")
print(f"   Known faces: {len(automation.known_faces)}")

print("\n📝 Starting automation...")
automation.start()

print("\n⏳ Running for 30 seconds...")
print("   Make sure VLC is open with camera stream!")
print("   Stand in front of camera!")
print()

try:
    for i in range(30):
        time.sleep(1)
        if i % 5 == 0:
            print(f"   ... {i} seconds elapsed")
except KeyboardInterrupt:
    print("\n\n⏹️ Interrupted by user")

print("\n🛑 Stopping automation...")
automation.stop()

print("\n✅ Test complete!")
print(f"   Processed count: {len(automation.last_processed)}")
if automation.last_processed:
    print(f"   Marked attendance for: {list(automation.last_processed.keys())}")
