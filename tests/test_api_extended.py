"""Тесты новой функциональности: streams, >=15 станций, ошибки, legacy.

Покрывают ASSERT-01, 02, 06, 07, 08. Синхронные (как baseline), без
pytest-asyncio: приложение и фикстура client — синхронные.
"""
import json

from backend.data_loader import load_stations
from backend.models import Station


# ASSERT-01: минимум 15 станций, total = длина массива
def test_minimum_15_stations_and_total_matches(client):
    resp = client.get("/api/stations")
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data["stations"], list)
    assert len(data["stations"]) >= 15
    assert data["total"] == len(data["stations"])


# ASSERT-02: каждая станция имеет streams с bitrate и url
def test_every_station_has_streams_array(client):
    resp = client.get("/api/stations")
    assert resp.status_code == 200
    for s in resp.json()["stations"]:
        assert isinstance(s.get("streams"), list)
        for stream in s["streams"]:
            assert isinstance(stream.get("bitrate"), int)
            assert isinstance(stream.get("url"), str) and stream["url"]


# ASSERT-06: 500 при отсутствии файла станций
def test_internal_error_on_missing_stations_file(client, monkeypatch):
    def raise_file_not_found(_p):
        raise FileNotFoundError("stations.json not found")

    monkeypatch.setattr("backend.main.load_stations", raise_file_not_found)
    resp = client.get("/api/stations")
    assert resp.status_code == 500
    assert "detail" in resp.json()


# ASSERT-07: legacy-запись (url+bitrate без streams) включается в ответ
def test_legacy_station_without_streams_is_included(client, monkeypatch):
    def load(_p):
        return [
            Station(id="legacy", name="Old Radio", genre="Oldies",
                    url="http://example.com/stream", bitrate=128),
            Station(id="modern", name="New Radio", genre="Rock",
                    streams=[{"bitrate": 256, "url": "http://example.com/rock"}]),
        ]

    monkeypatch.setattr("backend.main.load_stations", load)
    resp = client.get("/api/stations")
    assert resp.status_code == 200
    stations = resp.json()["stations"]
    assert {s["id"] for s in stations} == {"legacy", "modern"}
    legacy = next(s for s in stations if s["id"] == "legacy")
    assert "streams" in legacy  # поле есть (пустой список — не потеряна запись)


# ASSERT-08: невалидные записи пропускаются, валидные загружаются
def test_invalid_records_skipped_valid_ones_loaded(tmp_path):
    f = tmp_path / "stations.json"
    f.write_text(json.dumps([
        {"id": "1", "name": "Valid", "genre": "Rock",
         "streams": [{"bitrate": 128, "url": "http://ok.com"}]},
        {"id": "2", "name": "", "genre": "Empty", "streams": []},
        {"id": "3", "name": "Bad bitrate", "genre": "Bad",
         "streams": [{"bitrate": -5, "url": "http://bad.com"}]},
        {"id": "4", "name": "Another", "genre": "Pop",
         "streams": [{"bitrate": 256, "url": "http://another.com"}]},
    ]))
    stations = load_stations(str(f))
    assert {s.id for s in stations} == {"1", "4"}
