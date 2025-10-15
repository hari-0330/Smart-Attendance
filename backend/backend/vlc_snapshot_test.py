#!/usr/bin/env python3
"""
Test VLC snapshot with different methods
"""
import subprocess
import time
import os
import cv2

def test_vlc_snapshot():
    """Test VLC snapshot capture"""
    
    vlc_path = r"C:\Program Files\VideoLAN\VLC\vlc.exe"
    rtsp_url = "rtsp://harikrishnan:harikrishnan@10.218.116.108/stream1"
    output_file = "vlc_snapshot_test.jpg"
    
    print("=" * 60)
    print("Testing VLC Snapshot Methods")
    print("=" * 60)
    
    # Method 1: Using dummy interface with snapshot
    print("\nMethod 1: Dummy interface with snapshot...")
    cmd1 = [
        vlc_path,
        rtsp_url,
        '--intf=dummy',
        '--dummy-quiet',
        '--video-filter=scene',
        '--vout=dummy',
        '--aout=none',
        '--scene-format=jpg',
        '--scene-ratio=1',
        '--scene-prefix=vlc_snap',
        f'--scene-path={os.getcwd()}',
        '--scene-replace',
        '--run-time=5',
        '--rtsp-tcp',
        'vlc://quit'
    ]
    
    try:
        print("   Running VLC...")
        subprocess.run(cmd1, timeout=10, capture_output=True)
        time.sleep(2)
        
        # Check for file
        if os.path.exists('vlc_snap00001.jpg'):
            print("   ✅ Snapshot created: vlc_snap00001.jpg")
            frame = cv2.imread('vlc_snap00001.jpg')
            if frame is not None:
                print(f"   ✅ Frame size: {frame.shape}")
                return True
        else:
            print("   ❌ No snapshot file created")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Method 2: Using snapshot-sequential
    print("\nMethod 2: Sequential snapshots...")
    cmd2 = [
        vlc_path,
        rtsp_url,
        '--intf=dummy',
        '--dummy-quiet',
        '--video-filter=scene',
        '--vout=dummy',
        '--aout=none',
        '--scene-format=jpg',
        '--scene-ratio=24',  # Capture every 24th frame
        '--scene-prefix=snap',
        f'--scene-path={os.getcwd()}',
        '--scene-replace',
        '--run-time=5',
        '--rtsp-tcp',
        'vlc://quit'
    ]
    
    try:
        print("   Running VLC...")
        subprocess.run(cmd2, timeout=10, capture_output=True)
        time.sleep(2)
        
        # Check for file
        snap_file = 'snap00001.jpg'
        if os.path.exists(snap_file):
            print(f"   ✅ Snapshot created: {snap_file}")
            frame = cv2.imread(snap_file)
            if frame is not None:
                print(f"   ✅ Frame size: {frame.shape}")
                return True
        else:
            print("   ❌ No snapshot file created")
            # List files to see what was created
            jpg_files = [f for f in os.listdir('.') if f.endswith('.jpg')]
            if jpg_files:
                print(f"   Found JPG files: {jpg_files}")
            
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Method 3: Direct snapshot command
    print("\nMethod 3: Direct VLC snapshot...")
    cmd3 = [
        vlc_path,
        rtsp_url,
        f'--snapshot-path={os.getcwd()}',
        '--snapshot-prefix=direct',
        '--snapshot-format=jpg',
        '--intf=dummy',
        '--dummy-quiet',
        '--run-time=3',
        '--rtsp-tcp',
        'vlc://quit'
    ]
    
    try:
        print("   Running VLC...")
        result = subprocess.run(cmd3, timeout=10, capture_output=True, text=True)
        time.sleep(2)
        
        # Check for any new jpg files
        jpg_files = [f for f in os.listdir('.') if f.startswith('direct') and f.endswith('.jpg')]
        if jpg_files:
            print(f"   ✅ Snapshots created: {jpg_files}")
            frame = cv2.imread(jpg_files[0])
            if frame is not None:
                print(f"   ✅ Frame size: {frame.shape}")
                return True
        else:
            print("   ❌ No snapshot file created")
            
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    return False

if __name__ == "__main__":
    success = test_vlc_snapshot()
    
    if success:
        print("\n🎉 VLC snapshot works!")
    else:
        print("\n❌ All VLC snapshot methods failed")
        print("\n💡 The camera might have specific requirements")
        print("   that prevent automated frame capture.")
