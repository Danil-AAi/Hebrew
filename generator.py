import os
import uuid
import datetime
import subprocess
from models import SessionLocal, Song

MUSIC_DIR = "music_files"

if not os.path.exists(MUSIC_DIR):
    os.makedirs(MUSIC_DIR)

def generate_placeholder_music():
    """Generates a short placeholder silent mp3 file using ffmpeg."""
    filename = f"{uuid.uuid4()}.mp3"
    filepath = os.path.join(MUSIC_DIR, filename)

    # Generate 30 seconds of "music" (sine wave for now)
    # ffmpeg -f lavfi -i "sine=frequency=440:duration=30" -acodec libmp3lame output.mp3
    try:
        subprocess.run([
            "ffmpeg", "-y", "-f", "lavfi", "-i", "sine=frequency=440:duration=30",
            "-acodec", "libmp3lame", filepath
        ], check=True, capture_output=True)
        return filename, filepath
    except subprocess.CalledProcessError as e:
        print(f"Error generating music: {e.stderr.decode()}")
        return None, None

def add_song_to_db(filename, filepath):
    db = SessionLocal()
    try:
        new_song = Song(
            filename=filename,
            filepath=filepath,
            created_at=datetime.datetime.now(datetime.timezone.utc)
        )
        db.add(new_song)
        db.commit()
        db.refresh(new_song)
        return new_song
    finally:
        db.close()

def generate_and_save():
    print("Generating new song...")
    filename, filepath = generate_placeholder_music()
    if filename and filepath:
        song = add_song_to_db(filename, filepath)
        print(f"Song generated and saved: {song.filename}")
        return song
    return None

if __name__ == "__main__":
    generate_and_save()
