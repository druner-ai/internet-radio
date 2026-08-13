import json
import logging
from pathlib import Path
from typing import List
from pydantic import ValidationError
from backend.models import Station

logger = logging.getLogger(__name__)


def load_stations(file_path: str) -> List[Station]:
    """Load stations from JSON file, validate and return list of Station objects.

    Raises:
        FileNotFoundError: if file does not exist.
        ValueError: if JSON is invalid or no valid stations found.
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Stations file not found: {file_path}")

    try:
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON in stations file: {e}")

    if not isinstance(data, list):
        raise ValueError("Stations file must contain a JSON array")

    stations = []
    for item in data:
        try:
            station = Station.model_validate(item)
            stations.append(station)
        except ValidationError as e:
            logger.warning(f"Skipping invalid station entry: {item}, error: {e}")

    if not stations:
        raise ValueError("No valid stations found in file")

    return stations
