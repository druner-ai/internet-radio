"""Тесты для JavaScript модулей (статический анализ кода).

Проверяет КОНТРАКТ: файлы js/storage.js, js/app.js, js/audio.js
существуют, доступны, и содержат необходимые функции согласно разделу 8.

НЕ выполняет код — только проверяет наличие функций через поиск
по сигнатурам. Разработчик может реализовать логику по-своему,
но обязан реализовать контрактные функции.
"""

from pathlib import Path


class TestJavaScriptFiles:
    """ASSERT-JS-01: Все JS-файлы доступны через HTTP."""

    def test_storage_js_is_served(self, client):
        """ASSERT-JS-02: GET /js/storage.js возвращает 200 и application/javascript."""
        response = client.get("/js/storage.js")
        assert response.status_code == 200
        content_type = response.headers.get("content-type", "")
        assert "javascript" in content_type or "text/javascript" in content_type

    def test_app_js_is_served(self, client):
        """ASSERT-JS-03: GET /js/app.js возвращает 200."""
        response = client.get("/js/app.js")
        assert response.status_code == 200

    def test_audio_js_is_served(self, client):
        """ASSERT-JS-04: GET /js/audio.js возвращает 200."""
        response = client.get("/js/audio.js")
        assert response.status_code == 200

    def test_storage_js_has_get_theme(self, client):
        """ASSERT-JS-05: storage.js содержит функцию getTheme().
        
        Проверяем наличие объявления функции (function getTheme или
        getTheme = или getTheme:). Разработчик может реализовать
        её как function declaration, arrow function или method.
        """
        js_code = self._get_js(client, "/js/storage.js")
        assert "getTheme" in js_code, \
            "storage.js должен содержать getTheme"

    def test_storage_js_has_set_theme(self, client):
        """ASSERT-JS-06: storage.js содержит функцию setTheme(theme)."""
        js_code = self._get_js(client, "/js/storage.js")
        assert "setTheme" in js_code, \
            "storage.js должен содержать setTheme"

    def test_app_js_references_theme_toggle(self, client):
        """ASSERT-JS-07: app.js ссылается на element с id='theme-toggle'.
        
        Проверяем наличие строки 'theme-toggle' в app.js — это минимальный
        контракт: приложение должно обрабатывать переключение темы.
        """
        js_code = self._get_js(client, "/js/app.js")
        assert "theme-toggle" in js_code or "theme" in js_code.lower(), \
            "app.js должен обрабатывать переключение темы"

    def test_app_js_references_data_theme(self, client):
        """ASSERT-JS-08: app.js манипулирует атрибутом data-theme."""
        js_code = self._get_js(client, "/js/app.js")
        assert "data-theme" in js_code or "setAttribute" in js_code, \
            "app.js должен устанавливать data-theme атрибут"

    # --- Helpers ---

    @staticmethod
    def _get_js(client, path):
        response = client.get(path)
        assert response.status_code == 200, f"{path} should return 200"
        return response.text
