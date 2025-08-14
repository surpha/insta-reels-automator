import os
import sys
import whisper

# --- Configuration ---
VIDEO_FILENAME = "final_clip.mp4"
TRANSCRIPT_FILENAME = "final_clip.txt"
SUBTITLES_FILENAME = "final_clip.srt"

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

def transcribe_audio(video_path: str):
    """
    Transcribes the audio of a video file using Whisper and saves the transcript
    and SRT subtitles.
    """
    print("🤖 Loading Whisper model... (This might take a moment)")
    # Using the 'base' model. Options: tiny, base, small, medium, large
    model = whisper.load_model("base")
    
    print(f"🎤 Transcribing audio from '{video_path}'...")
    # Set language to Hindi for better accuracy on Indian content
    result = model.transcribe(video_path, language="hi", fp16=False)
    
    # --- Save the full transcript as a .txt file ---
    with open(TRANSCRIPT_FILENAME, 'w', encoding='utf-8') as f:
        f.write(result['text'])
    print(f"✅ Full transcript saved to '{TRANSCRIPT_FILENAME}'")

    # --- Save subtitles as a .srt file ---
    with open(SUBTITLES_FILENAME, 'w', encoding='utf-8') as srt_file:
        for i, segment in enumerate(result['segments'], start=1):
            start_time = format_timestamp(segment['start'])
            end_time = format_timestamp(segment['end'])
            text = segment['text'].strip()
            
            srt_file.write(f"{i}\n")
            srt_file.write(f"{start_time} --> {end_time}\n")
            srt_file.write(f"{text}\n\n")
            
    print(f"✅ SRT subtitles saved to '{SUBTITLES_FILENAME}'")

if __name__ == "__main__":
    # Check if the video file exists before starting
    if not os.path.exists(VIDEO_FILENAME):
        print(f"❌ ERROR: The file '{VIDEO_FILENAME}' was not found.")
        print("Please make sure you are in the correct directory and the file exists.")
        sys.exit(1)
        
    transcribe_audio(VIDEO_FILENAME)
    print("\n🎉 Transcription complete!")