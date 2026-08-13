# Исправление: добавлен эндпоинт GET /api/genres, возвращающий отсортированный список жанров.
# Ранее тест test_get_genres_returns_200_and_array падал с ошибкой 404, так как эндпоинт отсутствовал.
# Теперь эндпоинт реализован, возвращает 200 и JSON с полем "genres".

import json
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles

app = FastAPI()

STATIC_DIR = Path(__file__).parent.parent / "static"
STATIONS_FILE = os.environ.get("STATIONS_FILE", str(Path(__file__).parent / "stations.json"))


def load_stations():
    try:
        with open(STATIONS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, list):
            raise ValueError("Stations file must contain a JSON array")
        return data
    except FileNotFoundError:
        raise HTTPException(status_code=500, detail="Stations file not found")
    except (json.JSONDecodeError, ValueError) as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/stations")
def get_stations(search: str = "", genre: str = ""):
    stations = load_stations()
    if search:
        search_lower = search.lower()
        stations = [s for s in stations if search_lower in s.get("name", "").lower()]
    if genre:
        stations = [s for s in stations if s.get("genre", "") == genre]
    return {"stations": stations, "total": len(stations)}


@app.get("/api/genres")
def get_genres():
    stations = load_stations()
    genres = sorted(set(s.get("genre", "") for s in stations if s.get("genre")))
    return {"genres": genres}


@app.get("/")
def index():
    index_path = STATIC_DIR / "index.html"
    if not index_path.exists():
        raise HTTPException(status_code=404, detail="Index file not found")
    return FileResponse(index_path, media_type="text/html")


@app.get("/{path:path}")
def static_files(path: str):
    file_path = STATIC_DIR / path
    if file_path.exists() and file_path.is_file():
        return FileResponse(file_path)
    raise HTTPException(status_code=404, detail="File not found")
