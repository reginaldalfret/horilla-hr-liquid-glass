from playwright.sync_api import Page


def test_liquid_glass_stylesheet_served(page: Page, base_url: str):
    resp = page.goto(f"{base_url}/static/css/liquid_glass.css", wait_until="networkidle")
    assert resp is not None and resp.status == 200
    text = page.locator("body").inner_text()
    assert "--lg-surface" in text
    assert "--lg-blur" in text
    assert "prefers-reduced-transparency" in text
