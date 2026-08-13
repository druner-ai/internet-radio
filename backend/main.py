import os
from pathlib import Path
from contextlib import asynccontextmanager
import struct
import zlib

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.data_loader import load_stations

STATIC_DIR = Path(__file__).parent.parent / "static"
STATIONS_FILE = os.environ.get("STATIONS_FILE", str(Path(__file__).parent / "stations.json"))


def _ensure_png_icons():
    """Create placeholder PNG icons if they don't exist."""
    icons = {
        "icon-192.png": 192,
        "icon-512.png": 512,
    }
    for filename, size in icons.items():
        filepath = STATIC_DIR / filename
        if not filepath.exists():
            _create_png(filepath, size, size)


def _create_png(filepath, width, height):
    """Generate a minimal solid-color PNG image."""
    # Each pixel: R G B A (transparent black)
    raw = b'\x00\x00\x00\x00' * width * height

    def chunk(chunk_type, data):
        body = chunk_type + data
        crc = struct.pack('>I', zlib.crc32(body) & 0xffffffff)
        return struct.pack('>I', len(data)) + body + crc

    ihdr = chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 6, 0, 0, 0))
    idat = chunk(b'IDAT', zlib.compress(raw))
    iend = chunk(b'IEND', b'')

    png = b'\x89PNG\r\n\x1a\n' + ihdr + idat + iend

    STATIC_DIR.mkdir(parents=True, exist_ok=True)
    with open(filepath, 'wb') as f:
        f.write(png)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: ensure static icons exist
    _ensure_png_icons()
    yield
    # Shutdown: nothing to clean up


app = FastAPI(lifespan=lifespan)


@app.get("/api/stations")
def get_stations(search: str = Query(""), genre: str = Query("")):
    """Возвращает список радиостанций с фильтрацией по названию и жанру."""
    try:
        stations = load_stations(STATIONS_FILE)
    except (FileNotFoundError, ValueError) as e:
        raise HTTPException(status_code=500, detail=str(e))

    # Преобразуем модели в словари для фильтрации и ответа
    station_dicts = [s.model_dump(exclude_none=False) for s in stations]

    if search:
        search_lower = search.lower()
        station_dicts = [s for s in station_dicts if search_lower in s["name"].lower()]

    if genre:
        station_dicts = [s for s in station_dicts if s["genre"] == genre]

    return {"stations": station_dicts, "total": len(station_dicts)}


@app.get("/api/genres")
def get_genres():
    """Возвращает список уникальных жанров в алфавитном порядке."""
    try:
        stations = load_stations(STATIONS_FILE)
    except (FileNotFoundError, ValueError) as e:
        raise HTTPException(status_code=500, detail=str(e))

    genres = sorted({s.genre for s in stations})
    return {"genres": genres}


@app.get("/manifest.json")
def get_manifest():
    """Отдаёт PWA manifest с правильным content-type."""
    manifest_path = STATIC_DIR / "manifest.json"
    if not manifest_path.exists():
        raise HTTPException(status_code=404, detail="manifest.json not found")
    return FileResponse(
        manifest_path,
        media_type="application/manifest+json",
        headers={"Cache-Control": "public, max-age=3600"}
    )


@app.get("/")
def serve_index():
    """Serve the main index.html."""
    index_path = STATIC_DIR / "index.html"
    if not index_path.exists():
        raise HTTPException(status_code=404, detail="index.html not found")
    return FileResponse(index_path)


# Mount static files at the end, so API routes take precedence
app.mount("/", StaticFiles(directory=STATIC_DIR), name="static")