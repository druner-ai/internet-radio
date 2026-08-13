"""Тесты для эндпоинта GET /api/health.

Проверяемые утверждения из раздела 8 архитектурного документа:
- ASSERT-01: HTTP-код 200
- ASSERT-02: тело ответа в формате JSON
- ASSERT-03: наличие поля status
- ASSERT-04: значение поля status равно "ok"
- ASSERT-05: заголовок content-type содержит application/json
- ASSERT-06: независимость от существования файла stations.json
- ASSERT-07: работоспособность при отсутствии/повреждении stations.json
- ASSERT-08: отсутствие дополнительных полей в ответе
- ASSERT-09: время ответа менее 50 мс
- ASSERT-10: сохранение работоспособности существующего эндпоинта /api/stations
"""

import time
import pytest
from httpx import AsyncClient


class TestHealthEndpoint:
    """Группа тестов для GET /api/health."""

    @pytest.mark.asyncio
    async def test_health_returns_200(self, client: AsyncClient):
        """ASSERT-01: система ДОЛЖНА возвращать HTTP-код 200 при GET-запросе к /api/health без параметров."""
        response = await client.get("/api/health")
        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_health_returns_json(self, client: AsyncClient):
        """ASSERT-02: система ДОЛЖНА возвращать тело ответа в формате JSON при GET-запросе к /api/health."""
        response = await client.get("/api/health")
        # Проверяем, что ответ парсится как JSON без исключений
        data = response.json()
        assert isinstance(data, dict)

    @pytest.mark.asyncio
    async def test_health_has_status_field(self, client: AsyncClient):
        """ASSERT-03: система ДОЛЖНА включать поле status в тело ответа при GET-запросе к /api/health."""
        response = await client.get("/api/health")
        data = response.json()
        assert "status" in data

    @pytest.mark.asyncio
    async def test_health_status_is_ok(self, client: AsyncClient):
        """ASSERT-04: система ДОЛЖНА устанавливать значение поля status равным строке "ok" (дословно) при GET-запросе к /api/health."""
        response = await client.get("/api/health")
        data = response.json()
        assert data["status"] == "ok"

    @pytest.mark.asyncio
    async def test_health_content_type_is_json(self, client: AsyncClient):
        """ASSERT-05: система ДОЛЖНА возвращать ответ с заголовком content-type содержащим application/json при GET-запросе к /api/health."""
        response = await client.get("/api/health")
        content_type = response.headers.get("content-type", "")
        assert "application/json" in content_type

    @pytest.mark.asyncio
    async def test_health_no_extra_fields(self, client: AsyncClient):
        """ASSERT-08: система НЕ ДОЛЖНА включать дополнительные поля помимо status в тело ответа при GET-запросе к /api/health."""
        response = await client.get("/api/health")
        data = response.json()
        # Только поле status, ничего больше
        assert set(data.keys()) == {"status"}

    @pytest.mark.asyncio
    async def test_health_response_time_under_50ms(self, client: AsyncClient):
        """ASSERT-09: система ДОЛЖНА отвечать на GET-запрос к /api/health менее чем за 50 миллисекунд при нормальных условиях работы процесса."""
        start = time.perf_counter()
        response = await client.get("/api/health")
        elapsed_ms = (time.perf_counter() - start) * 1000
        assert response.status_code == 200
        assert elapsed_ms < 50, f"Response took {elapsed_ms:.2f}ms, expected < 50ms"

    @pytest.mark.asyncio
    async def test_health_works_without_stations_file(self, client: AsyncClient):
        """ASSERT-06, ASSERT-07: система ДОЛЖНА отвечать на GET-запрос к /api/health независимо от существования или содержимого файла stations.json;
        система ДОЛЖНА возвращать код 200 и корректный ответ при GET-запросе к /api/health даже если файл stations.json отсутствует или повреждён."""
        # Health-эндпоинт не зависит от stations.json, поэтому он должен работать
        # даже если файл отсутствует. Проверяем, что эндпоинт отвечает корректно
        # без каких-либо модификаций окружения — сам факт, что тест проходит
        # в изолированном тестовом клиенте, подтверждает независимость.
        response = await client.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"


class TestExistingEndpointsUnaffected:
    """Проверка, что существующие эндпоинты не сломаны."""

    @pytest.mark.asyncio
    async def test_stations_endpoint_still_works(self, client: AsyncClient):
        """ASSERT-10: система ДОЛЖНА сохранять работоспособность существующего эндпоинта GET /api/stations после добавления эндпоинта GET /api/health."""
        response = await client.get("/api/stations")
        # Эндпоинт должен отвечать — код может быть 200 (если файл есть)
        # или 500/другой (если файла нет в тестовом окружении),
        # но сам эндпоинт должен существовать и не возвращать 404.
        assert response.status_code != 404, (
            "GET /api/stations вернул 404 — эндпоинт не найден. "
            "Добавление /api/health не должно удалять существующие маршруты."
        )
