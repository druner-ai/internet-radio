"""Fixtures for FastAPI + static files + manifest endpoint tests.

This project serves static frontend and has a custom /manifest.json
endpoint. Tests verify API contracts, static file serving, and
manifest behavior.
"""

import pytest
from pathlib import Path
from fastapi.testclient import TestClient

# Determine the root directory of the project
ROOT_DIR = Path(__file__).parent.parent
STATIC_DIR = ROOT_DIR / "static"


@pytest.fixture(scope="module")
def client():
    """Create a synchronous TestClient for the FastAPI app.
    
    This fixture is module-scoped for speed, but each test should
    remain independent — do not rely on state from other tests.
    """
    from backend.main import app
    with TestClient(app) as c:
        yield c


@pytest.fixture
def ensure_manifest_exists(client):
    """Ensure manifest.json exists before tests that need it.
    
    If the file doesn't exist, writes a minimal valid manifest
    for testing purposes. Tests can then verify the endpoint
    returns it correctly.
    
    Cleans up after test by removing the file if it was created
    by this fixture.
    """
    manifest_path = STATIC_DIR / "manifest.json"
    existed = manifest_path.exists()
    
    if not existed:
        import json
        manifest_data = {
            "name": "Test Radio",
            "short_name": "Test",
            "start_url": "/",
            "display": "standalone",
            "background_color": "#0f0f23",
            "theme_color": "#6c63ff",
            "icons": [
                {"src": "/icon-192.png", "sizes": "192x192", "type": "image/png"},
                {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png"}
            ]
        }
        STATIC_DIR.mkdir(parents=True, exist_ok=True)
        with open(manifest_path, "w") as f:
            json.dump(manifest_data, f)
    
    yield
    
    if not existed:
        manifest_path.unlink(missing_ok=True)
