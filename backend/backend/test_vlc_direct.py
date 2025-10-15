#!/usr/bin/env python3
"""
Test VLC with RTSP stream directly
"""
import vlc
import time

def test_vlc_rtsp():
    print("=" * 60)
    print("Testing VLC RTSP Connection")
    print("=" * 60)
    
    # Test different URL formats
    urls = [
        "rtsp://harikrishnan:harikrishnan@10.218.116.108/stream1",
        "rtsp://harikrishnan:harikrishnan@10.218.116.108:554/stream1",
        "rtsp://10.218.116.108/stream1",
    ]
    
    for url in urls:
        print(f"\n🔌 Testing URL: {url}")
        
        try:
            # Create VLC instance with verbose logging
            instance = vlc.Instance('--verbose=2', '--rtsp-tcp')
            player = instance.media_player_new()
            
            # Create media
            media = instance.media_new(url)
            player.set_media(media)
            
            # Start playing
            player.play()
            
            # Wait and check states
            print("   Monitoring states...")
            for i in range(20):  # 10 seconds
                time.sleep(0.5)
                state = player.get_state()
                
                if i % 2 == 0:
                    print(f"   [{i*0.5:.1f}s] State: {state}")
                
                if state == vlc.State.Playing:
                    print(f"   ✅ SUCCESS! VLC is playing")
                    print(f"   Video dimensions: {player.video_get_width()} x {player.video_get_height()}")
                    player.stop()
                    return True
                
                if state == vlc.State.Error or state == vlc.State.Ended:
                    print(f"   ❌ FAILED with state: {state}")
                    break
            
            player.stop()
            
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    print("\n" + "=" * 60)
    print("❌ All URL formats failed")
    print("\n💡 Possible issues:")
    print("   1. Camera credentials might be wrong")
    print("   2. Camera might not allow VLC connections")
    print("   3. Network/firewall blocking")
    print("   4. RTSP port might be different (try 554)")
    return False

if __name__ == "__main__":
    test_vlc_rtsp()
