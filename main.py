from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from models import SessionLocal, Song
import datetime

app = FastAPI()

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

templates = Jinja2Templates(directory="templates")

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request, db: Session = Depends(get_db)):
    # Get the currently playing song (last one that started playing)
    current_song = db.query(Song).filter(Song.played_at != None).order_by(Song.played_at.desc()).first()
    return templates.TemplateResponse(
        request=request, name="index.html", context={"song": current_song}
    )

@app.get("/api/current")
async def get_current_song(db: Session = Depends(get_db)):
    current_song = db.query(Song).filter(Song.played_at != None).order_by(Song.played_at.desc()).first()
    if not current_song:
        return {"message": "No song playing"}
    return {
        "id": current_song.id,
        "filename": current_song.filename,
        "is_saved": current_song.is_saved
    }

@app.post("/api/save/{song_id}")
async def save_song(song_id: int, db: Session = Depends(get_db)):
    song = db.query(Song).filter(Song.id == song_id).first()
    if not song:
        raise HTTPException(status_code=404, detail="Song not found")

    song.is_saved = True
    db.commit()
    return {"message": "Song saved successfully", "song_id": song_id}
