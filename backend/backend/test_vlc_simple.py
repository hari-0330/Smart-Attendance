#!/usr/bin/env python3
"""Simple VLC test"""

print("Testing VLC installation...")

try:
    import vlc
    print("✅ python-vlc is installed")
    print(f"   Version: {vlc.__version__}")
    
    # Try to create instance
    instance = vlc.Instance('--quiet')
    print("✅ VLC instance created successfully")
    
    # Check if VLC is actually installed on system
    player = instance.media_player_new()
    print("✅ VLC media player created")
    
    print("\n🎉 VLC is ready to use!")
    
except ImportError as e:
    print(f"❌ python-vlc not installed: {e}")
    print("   Run: pip install python-vlc")
    
except Exception as e:
    print(f"❌ VLC error: {e}")
    print("\n⚠️ python-vlc is installed but VLC media player might not be installed on your system")
    print("   Download VLC from: https://www.videolan.org/vlc/")
