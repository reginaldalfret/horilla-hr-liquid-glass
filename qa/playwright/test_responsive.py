import pytest
from playwright.sync_api import Page

VIEWPORTS = [
    ("desktop_1440x900", 1440, 900),
    ("laptop_1366x768", 1366, 768),
    ("tablet_768x1024", 768, 1024),
    ("mobile_390x844", 390, 844),
]


@pytest.mark.parametrize("label,width,height", VIEWPORTS)
def test_login_responsive_no_overflow(page: Page, base_url: str, artifacts_dir, label: str, width: int, height: int):
    page.set_viewport_size({"width": width, "height": height})
    resp = page.goto(f"{base_url}/login/", wait_until="networkidle")
    assert resp is not None and resp.status == 200

    overflow = page.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth + 1")
    assert not overflow, f"Horizontal overflow detected at {label}"
    page.screenshot(path=str(artifacts_dir / f"login_{label}.png"), full_page=True)
