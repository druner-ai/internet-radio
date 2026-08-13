import os
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.data_loader import load_stations

app = FastAPI()

STATIC_DIR = Path(__file__).parent.parent / "static"
STATIONS_FILE = os.environ.get("STATIONS_FILE", str(Path(__file__).parent / "stations.json"))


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


@app.get("/")
async def root():
    """Отдаёт главную HTML-страницу."""
    return FileResponse(STATIC_DIR / "index.html")


# Раздача статических файлов
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
