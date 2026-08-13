"""Тесты для CSS дизайн-токенов (раздел 8: дизайн-токены, темы).

Проверяет КОНТРАКТ через статический анализ styles.css:
- :root содержит все обязательные custom properties
- [data-theme="dark"] переопределяет их
- Оба блока присутствуют в файле

НЕ проверяет точные значения цветов — только наличие переменных.
"""

from pathlib import Path


class TestDesignTokens:
    """ASSERT-TOKENS-01: styles.css должен существовать и быть доступен."""

    def test_styles_css_is_served(self, client):
        """ASSERT-TOKENS-02: GET /css/styles.css возвращает 200 и text/css."""
        response = client.get("/css/styles.css")
        assert response.status_code == 200
        content_type = response.headers.get("content-type", "")
        assert "text/css" in content_type

    def test_root_has_color_bg(self, client):
        """ASSERT-TOKENS-03: :root содержит --color-bg."""
        css = self._get_css(client)
        assert "--color-bg" in css, ":root должен объявлять --color-bg"

    def test_root_has_color_text(self, client):
        """ASSERT-TOKENS-04: :root содержит --color-text."""
        css = self._get_css(client)
        assert "--color-text" in css, ":root должен объявлять --color-text"

    def test_root_has_color_primary(self, client):
        """ASSERT-TOKENS-05: :root содержит --color-primary."""
        css = self._get_css(client)
        assert "--color-primary" in css, ":root должен объявлять --color-primary"

    def test_root_has_color_surface(self, client):
        """ASSERT-TOKENS-06: :root содержит --color-surface."""
        css = self._get_css(client)
        assert "--color-surface" in css, ":root должен объявлять --color-surface"

    def test_root_has_font_family(self, client):
        """ASSERT-TOKENS-07: :root содержит --font-family."""
        css = self._get_css(client)
        assert "--font-family" in css, ":root должен объявлять --font-family"

    def test_root_has_spacing_tokens(self, client):
        """ASSERT-TOKENS-08: :root содержит токены отступов (--space-sm, --space-md, --space-lg)."""
        css = self._get_css(client)
        for token in ["--space-sm", "--space-md", "--space-lg"]:
            assert token in css, f":root должен объявлять {token}"

    def test_root_has_radius_tokens(self, client):
        """ASSERT-TOKENS-09: :root содержит токены радиусов (--radius-sm, --radius-md)."""
        css = self._get_css(client)
        for token in ["--radius-sm", "--radius-md"]:
            assert token in css, f":root должен объявлять {token}"

    def test_root_has_shadow_tokens(self, client):
        """ASSERT-TOKENS-10: :root содержит --shadow-sm и --shadow-md."""
        css = self._get_css(client)
        for token in ["--shadow-sm", "--shadow-md"]:
            assert token in css, f":root должен объявлять {token}"

    def test_dark_theme_selector_exists(self, client):
        """ASSERT-TOKENS-11: styles.css содержит селектор [data-theme="dark"]."""
        css = self._get_css(client)
        assert '[data-theme="dark"]' in css or "[data-theme=dark]" in css, \
            "Должен быть селектор [data-theme='dark']"

    def test_dark_theme_overrides_color_bg(self, client):
        """ASSERT-TOKENS-12: [data-theme="dark"] переопределяет --color-bg."""
        css = self._get_css(client)
        # Проверяем, что внутри data-theme="dark" есть --color-bg
        dark_section = self._extract_dark_section(css)
        assert dark_section is not None, "Не найден блок [data-theme='dark']"
        assert "--color-bg" in dark_section, \
            "Тёмная тема должна переопределять --color-bg"

    def test_dark_theme_overrides_color_text(self, client):
        """ASSERT-TOKENS-13: [data-theme="dark"] переопределяет --color-text."""
        css = self._get_css(client)
        dark_section = self._extract_dark_section(css)
        assert dark_section is not None
        assert "--color-text" in dark_section, \
            "Тёмная тема должна переопределять --color-text"

    def test_layout_uses_100vh_or_100dvh(self, client):
        """ASSERT-LAYOUT-01: styles.css использует 100dvh или 100vh для высоты."""
        css = self._get_css(client)
        # Проверяем наличие высоты во весь viewport
        assert "100dvh" in css or "100vh" in css, \
            "Должен использоваться viewport height (100dvh с fallback 100vh)"

    def test_layout_has_overflow_hidden(self, client):
        """ASSERT-LAYOUT-02: styles.css содержит overflow: hidden для предотвращения прокрутки."""
        css = self._get_css(client)
        assert "overflow: hidden" in css or "overflow:hidden" in css, \
            "Корневой контейнер должен иметь overflow: hidden"

    # --- Helpers ---

    @staticmethod
    def _get_css(client):
        """Получить содержимое styles.css."""
        response = client.get("/css/styles.css")
        assert response.status_code == 200
        return response.text

    @staticmethod
    def _extract_dark_section(css: str) -> str | None:
        """Извлечь содержимое блока тёмной темы.
        
        Ищет [data-theme="dark"] { ... } и возвращает его содержимое.
        """
        # Простой поиск: находим data-theme="dark" и идём до закрывающей скобки
        import re
        # Ищем блок с data-theme
        patterns = [
            r'\[data-theme\s*=\s*"dark"\s*\]\s*\{([^}]*)\}',
            r'\[data-theme\s*=\s*dark\s*\]\s*\{([^}]*)\}',
        ]
        for pattern in patterns:
            match = re.search(pattern, css, re.DOTALL)
            if match:
                return match.group(1)
        return None
