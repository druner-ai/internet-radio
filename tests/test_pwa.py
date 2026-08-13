"""Tests for PWA infrastructure and frontend static files.

Covers assertions from section 8 of the architecture document.
"""
import json
import re

import pytest
from fastapi.testclient import TestClient

from backend.main import app


@pytest.fixture
def static_client():
    """TestClient for static file serving without DB overrides."""
    return TestClient(app)


class TestManifestJson:
    """ASSERT-01, ASSERT-02, ASSERT-03: manifest.json serving and content."""

    def test_manifest_served_with_correct_content_type(self, static_client):
        """ASSERT-01: GET /manifest.json returns 200 and application/json."""
        response = static_client.get("/manifest.json")
        assert response.status_code == 200
        assert response.headers["content-type"] == "application/json"

    def test_manifest_contains_required_fields(self, static_client):
        """ASSERT-02: manifest.json includes name, start_url, display."""
        response = static_client.get("/manifest.json")
        data = response.json()
        assert data["name"] == "Internet Radio"
        assert data["start_url"] == "/"
        assert data["display"] == "standalone"

    def test_manifest_icons_array(self, static_client):
        """ASSERT-03: manifest.json has icons array with src, sizes, type."""
        response = static_client.get("/manifest.json")
        data = response.json()
        assert "icons" in data
        assert isinstance(data["icons"], list)
        assert len(data["icons"]) >= 1
        icon = data["icons"][0]
        assert "src" in icon
        assert "sizes" in icon
        assert "type" in icon


class TestIndexHtmlMetaTags:
    """ASSERT-04, ASSERT-05, ASSERT-06, ASSERT-07, ASSERT-11: index.html PWA meta tags."""

    def test_manifest_link(self, static_client):
        """ASSERT-04: index.html contains <link rel="manifest" href="/manifest.json">."""
        response = static_client.get("/index.html")
        html = response.text
        # Check for link tag with rel="manifest" and href="/manifest.json"
        pattern = r'<link[^>]+rel=["\']manifest["\'][^>]+href=["\']/manifest\.json["\']'
        assert re.search(pattern, html), "Missing manifest link"

    def test_apple_mobile_web_app_capable(self, static_client):
        """ASSERT-05: index.html contains <meta name="apple-mobile-web-app-capable" content="yes">."""
        response = static_client.get("/index.html")
        html = response.text
        pattern = r'<meta[^>]+name=["\']apple-mobile-web-app-capable["\'][^>]+content=["\']yes["\']'
        assert re.search(pattern, html), "Missing apple-mobile-web-app-capable meta"

    def test_apple_touch_icon_link(self, static_client):
        """ASSERT-06: index.html contains <link rel="apple-touch-icon" href="...">."""
        response = static_client.get("/index.html")
        html = response.text
        pattern = r'<link[^>]+rel=["\']apple-touch-icon["\'][^>]+href=["\'][^"\']+["\']'
        assert re.search(pattern, html), "Missing apple-touch-icon link"

    def test_theme_color_meta(self, static_client):
        """ASSERT-07: index.html contains <meta name="theme-color" content="..."> with non-empty content."""
        response = static_client.get("/index.html")
        html = response.text
        pattern = r'<meta[^>]+name=["\']theme-color["\'][^>]+content=["\']([^"\']+)["\']'
        match = re.search(pattern, html)
        assert match, "Missing theme-color meta"
        content_value = match.group(1)
        assert content_value.strip() != "", "theme-color content must not be empty"

    def test_theme_toggle_button(self, static_client):
        """ASSERT-11: index.html contains <button id="theme-toggle">."""
        response = static_client.get("/index.html")
        html = response.text
        pattern = r'<button[^>]+id=["\']theme-toggle["\']'
        assert re.search(pattern, html), "Missing theme-toggle button"


class TestStylesCss:
    """ASSERT-08, ASSERT-09, ASSERT-10, ASSERT-12, ASSERT-16: styles.css design tokens and layout."""

    def test_light_theme_bg_variable(self, static_client):
        """ASSERT-08: styles.css defines --color-bg in :root."""
        response = static_client.get("/css/styles.css")
        css = response.text
        # Check that :root block contains --color-bg
        pattern = r':root\s*\{[^}]*--color-bg\s*:'
        assert re.search(pattern, css), "Missing --color-bg in :root"

    def test_dark_theme_bg_variable(self, static_client):
        """ASSERT-09: styles.css overrides --color-bg in [data-theme="dark"]."""
        response = static_client.get("/css/styles.css")
        css = response.text
        pattern = r'\[data-theme=["\']dark["\']\]\s*\{[^}]*--color-bg\s*:'
        assert re.search(pattern, css), "Missing --color-bg override for dark theme"

    def test_prefers_color_scheme_dark_media_query(self, static_client):
        """ASSERT-10: styles.css contains @media (prefers-color-scheme: dark) with design token overrides."""
        response = static_client.get("/css/styles.css")
        css = response.text
        # Check for the media query and at least one variable override inside
        pattern = r'@media\s*\(prefers-color-scheme\s*:\s*dark\)\s*\{[^}]*--[a-zA-Z-]+\s*:'
        assert re.search(pattern, css), "Missing prefers-color-scheme dark media query with variable overrides"

    def test_overflow_hidden_on_body_or_html(self, static_client):
        """ASSERT-12: styles.css sets overflow: hidden on body or html."""
        response = static_client.get("/css/styles.css")
        css = response.text
        # Check for overflow: hidden in a rule targeting body or html
        pattern = r'(body|html)\s*\{[^}]*overflow\s*:\s*hidden'
        assert re.search(pattern, css), "Missing overflow: hidden on body/html"

    def test_design_token_variables(self, static_client):
        """ASSERT-16: styles.css defines --font-family, --spacing, --radius in :root."""
        response = static_client.get("/css/styles.css")
        css = response.text
        # Extract the :root block
        root_match = re.search(r':root\s*\{([^}]+)\}', css)
        assert root_match, "Missing :root block"
        root_content = root_match.group(1)
        # Check for presence of each token (allow any naming convention)
        assert re.search(r'--font-family\s*:', root_content), "Missing --font-family in :root"
        assert re.search(r'--spacing\s*:', root_content), "Missing --spacing in :root"
        assert re.search(r'--radius\s*:', root_content), "Missing --radius in :root"


class TestThemeJs:
    """ASSERT-13, ASSERT-14: theme.js behaviour (static checks)."""

    def test_theme_js_reads_localstorage_key(self, static_client):
        """ASSERT-13: theme.js contains code reading 'radio-theme' from localStorage."""
        response = static_client.get("/js/theme.js")
        js = response.text
        assert "localStorage" in js, "theme.js must reference localStorage"
        # Check for the exact key (allow single or double quotes)
        assert re.search(r'["\']radio-theme["\']', js), "theme.js must read 'radio-theme' key"

    def test_theme_js_sets_data_theme_attribute(self, static_client):
        """ASSERT-14: theme.js sets data-theme on document.documentElement to 'light' or 'dark'."""
        response = static_client.get("/js/theme.js")
        js = response.text
        # Check for setting data-theme attribute
        assert "document.documentElement" in js, "theme.js must reference document.documentElement"
        # Look for dataset.theme or setAttribute('data-theme', ...)
        pattern = r'(dataset\.theme|setAttribute\s*\(\s*["\']data-theme["\'])'
        assert re.search(pattern, js), "theme.js must set data-theme attribute"
        # Ensure it sets to 'light' or 'dark' somewhere
        assert re.search(r'["\']light["\']', js) or re.search(r'["\']dark["\']', js), \
            "theme.js must reference 'light' or 'dark'"


class TestStaticAssets:
    """ASSERT-15: icon serving."""

    def test_icon_192_served(self, static_client):
        """ASSERT-15: GET /icons/icon-192.png returns 200."""
        response = static_client.get("/icons/icon-192.png")
        assert response.status_code == 200

    def test_index_html_served(self, static_client):
        """Sanity: index.html is served."""
        response = static_client.get("/index.html")
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]

    def test_styles_css_served(self, static_client):
        """Sanity: styles.css is served."""
        response = static_client.get("/css/styles.css")
        assert response.status_code == 200
        assert "text/css" in response.headers["content-type"]

    def test_theme_js_served(self, static_client):
        """Sanity: theme.js is served."""
        response = static_client.get("/js/theme.js")
        assert response.status_code == 200
        # Content type may be application/javascript or text/javascript
        assert "javascript" in response.headers["content-type"]
