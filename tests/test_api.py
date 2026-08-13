"""Базовые тесты API интернет-радио.

Дата-независимые: не привязаны к конкретному числу станций или жанрам,
только к контракту API. Это страховка, чтобы доработки не ломали существующее.
"""


def test_stations_returns_list_with_total(client):
    r = client.get("/api/stations")
    assert r.status_code == 200
    d = r.json()
    assert "stations" in d and isinstance(d["stations"], list)
    assert d["total"] == len(d["stations"])
    for s in d["stations"]:
        assert {"id", "name", "genre"} <= set(s)
        # схема потока: либо url+bitrate (legacy), либо streams (несколько битрейтов)
        assert ("url" in s and "bitrate" in s) or (
            "streams" in s and isinstance(s["streams"], list))


def test_stations_search_filters_by_name(client):
    r = client.get("/api/stations", params={"search": "groove"})
    assert r.status_code == 200
    stations = r.json()["stations"]
    assert stations and all("groove" in s["name"].lower() for s in stations)


def test_stations_genre_filter(client):
    r = client.get("/api/stations", params={"genre": "Chillout"})
    assert r.status_code == 200
    stations = r.json()["stations"]
    assert stations and all(s["genre"] == "Chillout" for s in stations)


def test_genres_sorted_unique(client):
    r = client.get("/api/genres")
    assert r.status_code == 200
    genres = r.json()["genres"]
    assert genres == sorted(set(genres))


def test_index_served_as_html_with_audio(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "text/html" in r.headers["content-type"]
    assert "<audio" in r.text


def test_nonexistent_returns_404(client):
    r = client.get("/no-such-file.xyz")
    assert r.status_code == 404
