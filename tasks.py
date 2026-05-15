import os
import datetime
import time
from apscheduler.schedulers.background import BackgroundScheduler
from models import SessionLocal, Song
from generator import generate_and_save

def cleanup_songs():
    """Deletes unsaved songs older than 24 hours, but only if they were played."""
    print("Running cleanup...")
    db = SessionLocal()
    try:
        # Define the threshold (24 hours ago)
        threshold = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=24)

        # Find unsaved songs older than threshold and that have been played
        to_delete = db.query(Song).filter(
            Song.is_saved == False,
            Song.played_at != None,
            Song.played_at < threshold
        ).all()

        for song in to_delete:
            print(f"Deleting unsaved song: {song.filename}")
            if os.path.exists(song.filepath):
                os.remove(song.filepath)
            db.delete(song)

        db.commit()
    finally:
        db.close()

def manage_queue():
    """Ensures there are always at least 5 unplayed songs in the queue."""
    db = SessionLocal()
    try:
        unplayed_count = db.query(Song).filter(Song.played_at == None).count()
        if unplayed_count < 5:
            print(f"Queue low ({unplayed_count}). Generating new music...")
            for _ in range(5 - unplayed_count):
                generate_and_save()
    finally:
        db.close()

if __name__ == "__main__":
    scheduler = BackgroundScheduler()
    scheduler.add_job(cleanup_songs, 'interval', hours=1)
    scheduler.add_job(manage_queue, 'interval', minutes=10)
    scheduler.start()

    print("Background tasks started. Press Ctrl+C to exit.")
    try:
        while True:
            time.sleep(1)
    except (KeyboardInterrupt, SystemExit):
        scheduler.shutdown()
