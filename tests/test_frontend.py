"""Тесты для статического фронтенда: index.html, PWA meta-теги, дизайн-токены.

Проверяет КОНТРАКТ: index.html отдаётся, содержит все обязательные
PWA meta-теги и ссылки согласно разделу 8 архитектурного документа.

НЕ проверяет вёрстку, пиксели, CSS-правила — только контрактные элементы.
"""

import re
from html.parser import HTMLParser


class MetaParser(HTMLParser):
    """Извлекает meta-теги и link-теги из HTML."""
    
    def __init__(self):
        super().__init__()
        self.meta_tags = []
        self.link_tags = []
        self.title_text = None
        self._in_title = False
        self._title_data = []
    
    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        if tag == "meta":
            self.meta_tags.append(attrs_dict)
        elif tag == "link":
            self.link_tags.append(attrs_dict)
        elif tag == "title":
            self._in_title = True
            self._title_data = []
    
    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
            self.title_text = "".join(self._title_data).strip()
    
    def handle_data(self, data):
        if self._in_title:
            self._title_data.append(data)


class TestIndexHtml:
    """ASSERT-HTML-01: GET / должен отдавать index.html с корректным Content-Type."""

    def test_index_html_returns_200(self, client):
        """ASSERT-HTML-02: GET / возвращает 200."""
        response = client.get("/")
        assert response.status_code == 200

    def test_index_html_content_type_is_html(self, client):
        """ASSERT-HTML-03: Content-Type ответа GET / — text/html."""
        response = client.get("/")
        assert response.status_code == 200
        content_type = response.headers.get("content-type", "")
        assert "text/html" in content_type

    def test_index_html_has_manifest_link(self, client):
        """ASSERT-HTML-04: В <head> есть <link rel="manifest" href="/manifest.json">. """
        response = client.get("/")
        assert response.status_code == 200
        parser = MetaParser()
        parser.feed(response.text)
        
        manifest_links = [
            link for link in parser.link_tags
            if link.get("rel") == "manifest"
        ]
        assert len(manifest_links) >= 1, "Should have <link rel='manifest'>"
        # Проверяем, что хотя бы один указывает на /manifest.json
        hrefs = [link.get("href", "") for link in manifest_links]
        assert any("/manifest.json" in h for h in hrefs), \
            f"manifest link should reference /manifest.json, got {hrefs}"

    def test_index_html_has_apple_touch_icon(self, client):
        """ASSERT-HTML-05: В <head> есть <link rel="apple-touch-icon">."""
        response = client.get("/")
        assert response.status_code == 200
        parser = MetaParser()
        parser.feed(response.text)
        
        apple_links = [
            link for link in parser.link_tags
            if link.get("rel") == "apple-touch-icon"
        ]
        assert len(apple_links) >= 1, "Should have <link rel='apple-touch-icon'>"

    def test_index_html_has_apple_mobile_web_app_capable(self, client):
        """ASSERT-HTML-06: Есть meta name="apple-mobile-web-app-capable" content="yes"."""
        response = client.get("/")
        assert response.status_code == 200
        parser = MetaParser()
        parser.feed(response.text)
        
        capable_meta = [
            m for m in parser.meta_tags
            if m.get("name") == "apple-mobile-web-app-capable"
        ]
        assert len(capable_meta) >= 1, "Should have apple-mobile-web-app-capable meta"
        assert any(m.get("content", "").lower() == "yes" for m in capable_meta), \
            "apple-mobile-web-app-capable content should be 'yes'"

    def test_index_html_has_apple_status_bar_style(self, client):
        """ASSERT-HTML-07: Есть meta name="apple-mobile-web-app-status-bar-style"."""
        response = client.get("/")
        assert response.status_code == 200
        parser = MetaParser()
        parser.feed(response.text)
        
        status_meta = [
            m for m in parser.meta_tags
            if m.get("name") == "apple-mobile-web-app-status-bar-style"
        ]
        assert len(status_meta) >= 1, "Should have apple-mobile-web-app-status-bar-style meta"

    def test_index_html_has_theme_color_meta(self, client):
        """ASSERT-HTML-08: Есть meta name="theme-color"."""
        response = client.get("/")
        assert response.status_code == 200
        parser = MetaParser()
        parser.feed(response.text)
        
        theme_meta = [
            m for m in parser.meta_tags
            if m.get("name") == "theme-color"
        ]
        assert len(theme_meta) >= 1, "Should have theme-color meta"
        # Контент не проверяем — это деталь реализации

    def test_index_html_has_viewport_meta(self, client):
        """ASSERT-HTML-09: Есть meta name="viewport" с viewport-fit=cover."""
        response = client.get("/")
        assert response.status_code == 200
        parser = MetaParser()
        parser.feed(response.text)
        
        viewport_meta = [
            m for m in parser.meta_tags
            if m.get("name") == "viewport"
        ]
        assert len(viewport_meta) >= 1, "Should have viewport meta"
        # viewport-fit=cover важен для PWA на iOS
        contents = [m.get("content", "") for m in viewport_meta]
        assert any("viewport-fit=cover" in c for c in contents), \
            "viewport meta should include viewport-fit=cover"
