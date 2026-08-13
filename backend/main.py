"""FastAPI приложение интернет-радио."""
import json
from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import JSONResponse

app = FastAPI()

STATIONS_FILE = Path("stations.json")


@app.get("/api/stations")
async def get_stations():
    """Возвращает список радиостанций из stations.json."""
    try:
        with open(STATIONS_FILE, "r", encoding="utf-8") as f:
            stations = json.load(f)
        return stations
    except Exception:
        return JSONResponse(
            status_code=500,
            content={"error": "Не удалось загрузить stations.json"},
        )


@app.get("/api/health")
async def health_check():
    """Эндпоинт проверки работоспособности."""
    return {"status": "ok"}
