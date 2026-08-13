# ARBITER: прав тест — ASSERT-MANIFEST-10 требует 404 при отсутствии manifest.json, тест содержит баг (отсутствует import pytest) — добавлен import pytest, исправлена NameError
"""Тесты для эндпоинта /manifest.json (раздел 8: PWA, манифест).

Каждый тест ссылается на утверждения из раздела 8 архитектурного документа,
описывая КОНТРАКТНОЕ поведение, а не реализацию.
"""

import json
import pytest


class TestManifestEndpoint:
    """ASSERT-MANIFEST-01: Эндпоинт GET /manifest.json должен существовать."""

    def test_manifest_endpoint_responds_200(self, client, ensure_manifest_exists):
        """ASSERT-MANIFEST-02: GET /manifest.json возвращает 200 при наличии файла."""
        response = client.get("/manifest.json")
        assert response.status_code == 200

    def test_manifest_content_type_is_correct(self, client, ensure_manifest_exists):
        """ASSERT-MANIFEST-03: Content-Type ответа — application/manifest+json."""
        response = client.get("/manifest.json")
        assert response.status_code == 200
        content_type = response.headers.get("content-type", "")
        # Content-Type может включать charset, поэтому проверяем наличие основного типа
        assert "application/manifest+json" in content_type

    def test_manifest_contains_required_fields(self, client, ensure_manifest_exists):
        """ASSERT-MANIFEST-04: Тело ответа содержит поля name, short_name, start_url, display, icons.
        
        Проверяем только КОНТРАКТНЫЕ поля из спеки — не привязываемся
        к конкретным значениям.
        """
        response = client.get("/manifest.json")
        assert response.status_code == 200
        data = response.json()
        
        assert "name" in data
        assert "short_name" in data
        assert "start_url" in data
        assert "display" in data
        assert "icons" in data

    def test_manifest_display_is_standalone(self, client, ensure_manifest_exists):
        """ASSERT-MANIFEST-05: display должен быть 'standalone' согласно спеке."""
        response = client.get("/manifest.json")
        assert response.status_code == 200
        data = response.json()
        assert data.get("display") == "standalone"

    def test_manifest_icons_is_non_empty_array(self, client, ensure_manifest_exists):
        """ASSERT-MANIFEST-06: icons — непустой массив."""
        response = client.get("/manifest.json")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data.get("icons"), list)
        assert len(data["icons"]) > 0

    def test_manifest_icons_have_required_fields(self, client, ensure_manifest_exists):
        """ASSERT-MANIFEST-07: Каждый элемент icons содержит src, sizes, type."""
        response = client.get("/manifest.json")
        assert response.status_code == 200
        data = response.json()
        for icon in data["icons"]:
            assert "src" in icon
            assert "sizes" in icon
            assert "type" in icon

    def test_manifest_icons_png_files_exist(self, client):
        """ASSERT-MANIFEST-08: Иконки PNG (192x192, 512x512) отдаются сервером (200).
        
        Проверяем, что статические файлы иконок действительно существуют
        и доступны через GET.
        """
        for size in ["192", "512"]:
            resp = client.get(f"/icon-{size}.png")
            assert resp.status_code == 200, f"Icon icon-{size}.png should exist"

    def test_manifest_returns_valid_json(self, client, ensure_manifest_exists):
        """ASSERT-MANIFEST-09: Ответ — валидный JSON."""
        response = client.get("/manifest.json")
        assert response.status_code == 200
        # Если json() не выбрасывает исключение — JSON валиден
        data = response.json()
        assert isinstance(data, dict)

    def test_manifest_404_when_file_missing(self, client):
        """ASSERT-MANIFEST-10: Если manifest.json не существует, эндпоинт возвращает 404.
        
        Этот тест НЕ использует фикстуру ensure_manifest_exists, поэтому
        должен проверять реальное окружение — если файла нет, сервер
        обязан вернуть 404.
        """
        from pathlib import Path
        manifest_path = Path(__file__).parent.parent / "static" / "manifest.json"
        if manifest_path.exists():
            pytest.skip("manifest.json exists — cannot test missing file scenario")
        
        response = client.get("/manifest.json")
        assert response.status_code == 404
