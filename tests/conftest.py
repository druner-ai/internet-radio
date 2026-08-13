# ARBITER: прав тест — «ASSERT-01: система ДОЛЖНА возвращать HTTP-код 200 при GET-запросе к /api/health без параметров» — conftest.py не добавлял корень проекта в sys.path, из-за чего импорт `from backend.main import app` падал с ModuleNotFoundError; добавлен sys.path.insert для корня проекта.
"""Fixtures для FastAPI тестов интернет-радио.

Ключевые принципы:
1. Нет БД — приложение читает stations.json через data_loader
2. scope="function" — изоляция тестов
3. dependency_overrides — подмена зависимостей FastAPI при необходимости
4. pytest-asyncio для async тестов
"""

import os
import sys

import pytest
from httpx import AsyncClient, ASGITransport

# Добавляем корень проекта в sys.path, чтобы импорт backend.main работал
# независимо от того, откуда запускается pytest.
_PROJECT_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..")
)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)


@pytest.fixture(scope="function")
async def client():
    """FastAPI test client."""
    from backend.main import app

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as ac:
        yield ac
