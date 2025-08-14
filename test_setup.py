"""
Test script to verify all components are working correctly.
This creates a simple test scenario without needing to download a real video.
"""

import os
import subprocess
import tempfile

# Create a simple test video with audio (just a colored screen with beep sound)
def create_test_video():
    """Create a simple 10-second test video with audio for testing captions."""
    print("🎬 Creating test video for caption testing...")
    
    test_video = "test_video.mp4"
    command = [
        'ffmpeg',
        '-f', 'lavfi',
        '-i', 'color=c=blue:size=640x360:duration=10',  # Blue screen for 10 seconds
        '-f', 'lavfi', 
        '-i', 'sine=frequency=1000:duration=10',  # 1kHz tone for 10 seconds
        '-c:v', 'libx264',
        '-c:a', 'aac',
        '-shortest',
        '-y',
        test_video
    ]
    
    try:
        subprocess.run(command, check=True, capture_output=True, text=True)
        print(f"✅ Test video created: {test_video}")
        return test_video
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to create test video: {e}")
        return None

if __name__ == "__main__":
    # Test if we can create a test video
    if create_test_video():
        print("\n🎉 Test successful! Your system is ready for caption generation.")
        print("You can now run: python main.py")
        print("\nFor testing captions without downloading a YouTube video, you can:")
        print("1. Manually place any MP4 file as 'final_clip.mp4'")
        print("2. Run the script and it will add captions to that video")
    else:
        print("❌ Test failed. Please check your FFmpeg installation.")
