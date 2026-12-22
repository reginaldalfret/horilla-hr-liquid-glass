from playwright.sync_api import Page


def test_login_page_renders_cleanly(page: Page, base_url: str, artifacts_dir):
    console_errors = []
    failed_requests = []

    page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
    page.on("response", lambda res: failed_requests.append((res.url, res.status)) if res.status >= 400 else None)

    resp = page.goto(f"{base_url}/login/", wait_until="networkidle")
    assert resp is not None and resp.status == 200
    assert "Horilla" in page.title()

    assert page.locator('input[name="username"]').is_visible()
    assert page.locator('input[name="password"]').is_visible()
    assert page.locator('button[type="submit"]').is_visible()

    # Check stylesheets and images loaded
    broken_imgs = page.evaluate(
        "Array.from(document.images).filter(i => !i.complete || i.naturalWidth === 0).map(i => i.src)"
    )
    assert broken_imgs == [], f"Broken images: {broken_imgs}"
    assert failed_requests == [], f"Failed requests: {failed_requests}"
    assert console_errors == [], f"Console errors: {console_errors}"

    page.screenshot(path=str(artifacts_dir / "login_desktop_1440x900.png"), full_page=True)
