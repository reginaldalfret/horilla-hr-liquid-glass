import json
from playwright.sync_api import Page


def test_health_endpoint(page: Page, base_url: str):
    resp = page.goto(f"{base_url}/health/", wait_until="networkidle")
    assert resp is not None and resp.status == 200
    body = json.loads(page.locator("body").inner_text())
    assert body.get("status") == "ok"
    assert body.get("product") == "horilla"
