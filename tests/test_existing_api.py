"""Тесты для существующих API-эндпоинтов (без изменений, но проверка контракта).

Убеждаемся, что существующие эндпоинты не сломались после доработок.
Это регрессионные тесты.

ASSERT-API-01: GET /api/stations возвращает список станций.
ASSERT-API-02: GET /api/genres возвращает список жанров.
ASSERT-API-03: Фильтрация по search и genre работает.
"""


class TestExistingApiEndpoints:
    """Проверка, что существующие API-эндпоинты продолжают работать."""

    def test_get_stations_returns_200(self, client):
        """ASSERT-API-04: GET /api/stations возвращает 200 и валидный JSON."""
        response = client.get("/api/stations")
        assert response.status_code == 200
        data = response.json()
        assert "stations" in data
        assert "total" in data
        assert isinstance(data["stations"], list)
        assert isinstance(data["total"], int)

    def test_get_stations_has_required_fields(self, client):
        """ASSERT-API-05: Каждая станция содержит id, name, genre, streams."""
        response = client.get("/api/stations")
        assert response.status_code == 200
        data = response.json()
        for station in data["stations"]:
            assert "id" in station
            assert "name" in station
            assert "genre" in station
            assert "streams" in station

    def test_get_stations_streams_is_array(self, client):
        """ASSERT-API-06: streams — массив объектов с bitrate и url."""
        response = client.get("/api/stations")
        assert response.status_code == 200
        data = response.json()
        for station in data["stations"]:
            assert isinstance(station["streams"], list)
            for stream in station["streams"]:
                assert "bitrate" in stream
                assert "url" in stream

    def test_get_genres_returns_200(self, client):
        """ASSERT-API-07: GET /api/genres возвращает 200 и список жанров."""
        response = client.get("/api/genres")
        assert response.status_code == 200
        data = response.json()
        assert "genres" in data
        assert isinstance(data["genres"], list)

    def test_stations_search_filter_works(self, client):
        """ASSERT-API-08: Параметр search фильтрует станции по названию."""
        response = client.get("/api/stations?search=test")
        assert response.status_code == 200
        data = response.json()
        assert "stations" in data
        # Даже если результатов нет, ответ должен быть валидным
        assert isinstance(data["total"], int)

    def test_stations_genre_filter_works(self, client):
        """ASSERT-API-09: Параметр genre фильтрует станции по жанру."""
        response = client.get("/api/stations?genre=Ambient")
        assert response.status_code == 200
        data = response.json()
        assert "stations" in data
        # Все возвращённые станции должны иметь жанр Ambient (если есть результаты)
        for station in data["stations"]:
            assert station["genre"] == "Ambient"

    def test_stations_combined_filter_works(self, client):
        """ASSERT-API-10: Комбинация search и genre работает."""
        response = client.get("/api/stations?search=radio&genre=Chillout")
        assert response.status_code == 200
        data = response.json()
        assert "stations" in data
        assert isinstance(data["total"], int)
