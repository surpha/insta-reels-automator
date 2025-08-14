# Instagram Reels with Captions - Features Added! 🎬

## New Features Added:
✨ **Automatic Caption Generation** - Now your reels will have trendy captions burned into the video!

## How it works:
1. **Download** a YouTube video
2. **Clip** it to your desired timeframe
3. **Transcribe** the audio using OpenAI Whisper
4. **Add stylish captions** directly to the video

## Caption Styles Available:
1. **Classic Bold** - White text with black outline (most readable)
2. **Modern Minimal** - Clean white text
3. **Colorful Pop** - Yellow text with strong outline
4. **Gradient Style** - Blue to white gradient effect

## Usage:
```bash
python main.py
```

The script will ask you:
- YouTube URL
- Start time (e.g., 00:01:32)
- End time (e.g., 00:01:55)
- Whether you want captions (y/n)
- Caption style preference (1-4)

## Output Files:
- `final_clip.mp4` - Your clipped video without captions
- `final_clip_with_captions.mp4` - Your Instagram-ready reel WITH captions! 🎉

## Technical Details:
- Uses **OpenAI Whisper** for highly accurate transcription
- Smart text chunking (max 6 words per caption for readability)
- Optimized subtitle timing
- Multiple trendy styles using FFmpeg
- Automatic cleanup of temporary files

## Tips for Best Results:
- Use videos with clear speech
- Keep clips under 60 seconds for Instagram reels
- Choose vertical/square videos for better mobile viewing
- Test different caption styles to see what works best for your content

## Requirements:
- All existing dependencies (yt-dlp, ffmpeg, whisper)
- No additional packages needed!

Now your reels will be much more engaging and accessible! 🚀
