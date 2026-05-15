import os
import time
import subprocess
import datetime
from sqlalchemy import and_
from models import SessionLocal, Song

# YouTube RTMP URL (should be set as environment variable)
YOUTUBE_URL = os.getenv("YOUTUBE_RTMP_URL", "rtmp://a.rtmp.youtube.com/live2/")
STREAM_KEY = os.getenv("YOUTUBE_STREAM_KEY", "")

def get_next_song():
    db = SessionLocal()
    try:
        # Get the oldest unplayed song
        song = db.query(Song).filter(Song.played_at == None).order_by(Song.created_at.asc()).first()
        return song
    finally:
        db.close()

def mark_as_playing(song_id):
    db = SessionLocal()
    try:
        song = db.query(Song).filter(Song.id == song_id).first()
        if song:
            song.played_at = datetime.datetime.now(datetime.timezone.utc)
            db.commit()
    finally:
        db.close()

def stream_song(filepath):
    if not STREAM_KEY:
        print("STREAM_KEY not set. Dry run...")
        # Placeholder for streaming
        print(f"Streaming {filepath} to {YOUTUBE_URL}")
        time.sleep(5) # Simulate playing for a short time
        return True

    # FFmpeg command for streaming
    # We need a static image for the video stream if we're only streaming audio
    # For now, let's assume we have a static image background.jpg
    command = [
        "ffmpeg", "-re", "-loop", "1", "-i", "background.jpg",
        "-i", filepath, "-c:v", "libx264", "-preset", "veryfast",
        "-b:v", "3000k", "-maxrate", "3000k", "-bufsize", "6000k",
        "-pix_fmt", "yuv420p", "-g", "60", "-c:a", "aac", "-b:a", "128k",
        "-shortest", "-f", "flv", f"{YOUTUBE_URL}{STREAM_KEY}"
    ]

    try:
        subprocess.run(command, check=True)
        return True
    except subprocess.CalledProcessError as e:
        print(f"FFmpeg error: {e}")
        return False

def main():
    while True:
        song = get_next_song()
        if song:
            print(f"Now playing: {song.filename}")
            mark_as_playing(song.id)
            stream_song(song.filepath)
        else:
            print("No songs in queue. Waiting...")
            time.sleep(10)

if __name__ == "__main__":
    # Create a dummy background image for ffmpeg
    if not os.path.exists("background.jpg"):
        subprocess.run([
            "ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=black:s=1280x720",
            "-frames:v", "1", "background.jpg"
        ])

    main()
