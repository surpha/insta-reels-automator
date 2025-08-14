import os
import subprocess
import sys
import whisper
import ssl
import urllib.request

# --- Configuration ---
SOURCE_VIDEO_FILENAME = "source_video.mp4"
FINAL_CLIP_FILENAME = "final_clip.mp4"
CLIP_WITH_CAPTIONS_FILENAME = "final_clip_with_captions.mp4"
SUBTITLES_FILENAME = "subtitles.srt"

def download_video(url: str, output_filename: str):
    """
    Downloads a video from the given YouTube URL using yt-dlp.
    """
    print(f"⬇️  Downloading video from {url}...")
    try:
        # Command to download the best quality mp4 video
        command = [
            'yt-dlp',
            '-f', 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            '-o', output_filename,
            url
        ]
        
        # Execute the command
        subprocess.run(command, check=True, capture_output=True, text=True)
        print(f"✅ Download complete. Video saved as '{output_filename}'")
        return True
    except subprocess.CalledProcessError as e:
        # If yt-dlp fails, print the error
        print("\n" + "="*50)
        print("❌ ERROR: yt-dlp failed to download the video.")
        print(f"Return Code: {e.returncode}")
        print(f"Error Output:\n{e.stderr}")
        print("="*50 + "\n")
        return False
    except FileNotFoundError:
        print("❌ ERROR: 'yt-dlp' command not found.")
        print("Please ensure yt-dlp is installed and accessible in your system's PATH.")
        return False


def clip_video(input_path: str, output_path: str, start_time: str, end_time: str):
    """
    Clips a video from the given start time to the end time using FFmpeg.
    """
    print(f"✂️  Clipping video from {start_time} to {end_time}...")
    try:
        # Command to clip the video without re-encoding (for speed)
        command = [
            'ffmpeg',
            '-i', input_path,
            '-ss', start_time,
            '-to', end_time,
            '-c', 'copy',  # '-c copy' is fast but can be inaccurate. Use '-c:v libx264 -c:a aac' for more precision.
            '-y', # Overwrite output file if it exists
            output_path
        ]
        
        # Execute the command
        subprocess.run(command, check=True, capture_output=True, text=True)
        print(f"✅ Clipping complete. Clip saved as '{output_path}'")
        return True
    except subprocess.CalledProcessError as e:
        # If ffmpeg fails, print the error
        print("\n" + "="*50)
        print("❌ ERROR: ffmpeg failed to clip the video.")
        print(f"Return Code: {e.returncode}")
        print(f"Error Output:\n{e.stderr}")
        print("="*50 + "\n")
        return False
    except FileNotFoundError:
        print("❌ ERROR: 'ffmpeg' command not found.")
        print("Please ensure FFmpeg is installed and accessible in your system's PATH.")
        sys.exit(1) # Exit because we can't proceed without ffmpeg


def format_timestamp(seconds: float):
    """Formats a time in seconds into the SRT timestamp format."""
    assert seconds >= 0, "non-negative timestamp expected"
    milliseconds = round(seconds * 1000.0)
    hours = milliseconds // 3_600_000
    milliseconds %= 3_600_000
    minutes = milliseconds // 60_000
    milliseconds %= 60_000
    seconds = milliseconds // 1_000
    milliseconds %= 1_000
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{milliseconds:03d}"


def fix_ssl_context():
    """
    Fix SSL context issues that can prevent Whisper from downloading models.
    """
    try:
        # Try to create an unverified HTTPS context for model downloading
        ssl._create_default_https_context = ssl._create_unverified_context
        return True
    except Exception as e:
        print(f"Warning: Could not fix SSL context: {e}")
        return False


def transcribe_and_create_subtitles(video_path: str, output_srt: str):
    """
    Transcribes the audio of a video file using Whisper and creates SRT subtitles.
    """
    print("🤖 Loading Whisper model for transcription...")
    
    # Fix SSL context issues
    fix_ssl_context()
    
    # Try different model sizes if base fails
    model_sizes = ["tiny", "base", "small"]
    model = None
    
    for model_size in model_sizes:
        try:
            print(f"Attempting to load '{model_size}' model...")
            model = whisper.load_model(model_size)
            print(f"✅ Successfully loaded '{model_size}' model")
            break
        except Exception as e:
            print(f"⚠️  Failed to load '{model_size}' model: {e}")
            if model_size == model_sizes[-1]:  # Last attempt
                print("❌ Could not load any Whisper model. Please check your internet connection.")
                print("💡 Try running: pip install --upgrade openai-whisper")
                return False
            continue
    
    if model is None:
        print("❌ Failed to load Whisper model")
        return False
    
    print(f"🎤 Transcribing audio from '{video_path}'...")
    try:
        # Transcribe the video - auto-detect language for flexibility
        result = model.transcribe(video_path, fp16=False)
    except Exception as e:
        print(f"❌ Transcription failed: {e}")
        return False
    
    # Create SRT subtitles with shorter segments for better readability
    try:
        with open(output_srt, 'w', encoding='utf-8') as srt_file:
            subtitle_index = 1
            for segment in result['segments']:
                start_time = format_timestamp(segment['start'])
                end_time = format_timestamp(segment['end'])
                text = segment['text'].strip()
                
                # Break long segments into shorter ones for better readability
                words = text.split()
                if len(words) > 6:  # If more than 6 words, split into chunks
                    word_chunks = [words[j:j+6] for j in range(0, len(words), 6)]
                    segment_duration = segment['end'] - segment['start']
                    chunk_duration = segment_duration / len(word_chunks)
                    
                    for chunk_idx, chunk in enumerate(word_chunks):
                        chunk_start = segment['start'] + (chunk_idx * chunk_duration)
                        chunk_end = min(segment['start'] + ((chunk_idx + 1) * chunk_duration), segment['end'])
                        
                        chunk_start_time = format_timestamp(chunk_start)
                        chunk_end_time = format_timestamp(chunk_end)
                        chunk_text = ' '.join(chunk).strip()
                        
                        if chunk_text:  # Only add non-empty chunks
                            srt_file.write(f"{subtitle_index}\n")
                            srt_file.write(f"{chunk_start_time} --> {chunk_end_time}\n")
                            srt_file.write(f"{chunk_text}\n\n")
                            subtitle_index += 1
                else:
                    if text:  # Only add non-empty text
                        srt_file.write(f"{subtitle_index}\n")
                        srt_file.write(f"{start_time} --> {end_time}\n")
                        srt_file.write(f"{text}\n\n")
                        subtitle_index += 1
        
        print(f"✅ Subtitles created: '{output_srt}'")
        return True
    except Exception as e:
        print(f"❌ Failed to create subtitle file: {e}")
        return False


def add_trendy_captions(input_video: str, srt_file: str, output_video: str):
    """
    Adds trendy, Instagram-style captions to the video using FFmpeg.
    """
    print("✨ Adding trendy captions to video...")
    
    # Check if subtitle file exists and has content
    if not os.path.exists(srt_file):
        print(f"❌ Subtitle file '{srt_file}' not found")
        return False
    
    # Check if subtitle file has content
    with open(srt_file, 'r', encoding='utf-8') as f:
        content = f.read().strip()
        if not content:
            print("⚠️  No subtitles found in the video. The video might not have speech.")
            print("Copying original video without captions...")
            try:
                # Just copy the original video if no subtitles
                command = ['cp', input_video, output_video]
                subprocess.run(command, check=True)
                print(f"✅ Video copied as '{output_video}' (no captions added)")
                return True
            except subprocess.CalledProcessError:
                return False
    
    # Ask user for caption style preference
    print("\nChoose caption style:")
    print("1. Classic Bold (White text, black outline)")
    print("2. Modern Minimal (Clean white text)")
    print("3. Colorful Pop (Yellow text, strong outline)")
    print("4. Gradient Style (Blue to white gradient)")
    
    style_choice = input("Enter choice (1-4) [default: 1]: ").strip() or "1"
    
    # Define different subtitle styles - simplified for better compatibility
    styles = {
        "1": "FontName=Arial,FontSize=24,PrimaryColour=&Hffffff,OutlineColour=&H000000,BorderStyle=1,Outline=2,Bold=1,Alignment=2",
        "2": "FontName=Arial,FontSize=22,PrimaryColour=&Hffffff,OutlineColour=&H000000,BorderStyle=1,Outline=1,Bold=0,Alignment=2", 
        "3": "FontName=Arial,FontSize=26,PrimaryColour=&H00ffff,OutlineColour=&H000000,BorderStyle=1,Outline=3,Bold=1,Alignment=2",
        "4": "FontName=Arial,FontSize=24,PrimaryColour=&Hffffff,OutlineColour=&H000040,BorderStyle=1,Outline=2,Bold=1,Alignment=2"
    }
    
    selected_style = styles.get(style_choice, styles["1"])
    
    try:
        # FFmpeg command to add stylish subtitles - using simpler approach
        command = [
            'ffmpeg',
            '-i', input_video,
            '-vf', f"subtitles={srt_file}:force_style='{selected_style}'",
            '-c:a', 'copy',  # Copy audio without re-encoding
            '-y',  # Overwrite output file
            output_video
        ]
        
        # Execute the command
        result = subprocess.run(command, check=True, capture_output=True, text=True)
        print(f"✅ Captions added! Final video saved as '{output_video}'")
        return True
    except subprocess.CalledProcessError as e:
        print("\n" + "="*50)
        print("❌ ERROR: Failed to add captions to video.")
        print(f"Return Code: {e.returncode}")
        print(f"Error Output:\n{e.stderr}")
        print("="*50 + "\n")
        
        # Fallback: try without custom styling
        print("🔄 Trying again with basic subtitle styling...")
        try:
            command = [
                'ffmpeg',
                '-i', input_video,
                '-vf', f"subtitles={srt_file}",
                '-c:a', 'copy',
                '-y',
                output_video
            ]
            subprocess.run(command, check=True, capture_output=True, text=True)
            print(f"✅ Basic captions added! Final video saved as '{output_video}'")
            return True
        except subprocess.CalledProcessError as e2:
            print(f"❌ Basic captioning also failed: {e2}")
            return False


def main():
    """
    Main function to run the workflow.
    """
    print("---  Reels Automator ---")
    
    # Get user input
    youtube_url = input("Enter the YouTube video URL: ")
    start_time = input("Enter the clip start time (e.g., 00:01:32): ")
    end_time = input("Enter the clip end time (e.g., 00:01:55): ")
    
    # Ask if user wants captions
    add_captions = input("Add trendy captions to the video? (y/n): ").lower().startswith('y')

    # Download the video
    if download_video(youtube_url, SOURCE_VIDEO_FILENAME):
        # If download is successful, clip the video
        if clip_video(SOURCE_VIDEO_FILENAME, FINAL_CLIP_FILENAME, start_time, end_time):
            print("\n🎉 Video clipping complete!")
            
            if add_captions:
                # Generate subtitles and add them to the video
                if transcribe_and_create_subtitles(FINAL_CLIP_FILENAME, SUBTITLES_FILENAME):
                    if add_trendy_captions(FINAL_CLIP_FILENAME, SUBTITLES_FILENAME, CLIP_WITH_CAPTIONS_FILENAME):
                        print(f"\n🎬 SUCCESS! Your Instagram-ready reel with captions is ready as '{CLIP_WITH_CAPTIONS_FILENAME}'")
                        
                        # Clean up intermediate files
                        try:
                            os.remove(SUBTITLES_FILENAME)
                            print("🧹 Cleaned up subtitle files")
                        except OSError:
                            pass
                    else:
                        print(f"\n⚠️  Caption generation failed. Your clip without captions is available as '{FINAL_CLIP_FILENAME}'")
                else:
                    print(f"\n⚠️  Transcription failed. Your clip without captions is available as '{FINAL_CLIP_FILENAME}'")
            else:
                print(f"\n🎉 Success! Your clip is ready as '{FINAL_CLIP_FILENAME}'.")
            
            # Optional: Clean up the large source file
            try:
                os.remove(SOURCE_VIDEO_FILENAME)
                print(f"🧹 Cleaned up source file: '{SOURCE_VIDEO_FILENAME}'")
            except OSError as e:
                print(f"Error cleaning up source file: {e}")


if __name__ == "__main__":
    main()