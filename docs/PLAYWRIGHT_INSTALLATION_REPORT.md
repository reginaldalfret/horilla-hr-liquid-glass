# Playwright Installation & Smoke Test Report

## WSL & Sandbox Findings
- **OS:** Fedora Linux 45 (WSL2)
- **WSLg:** Active (`DISPLAY=:0`, `WAYLAND_DISPLAY=wayland-0`)
- **Shared Libraries (`ldd`):** **ALL RESOLVED** for both `chrome` and `chrome-headless-shell`
- **Sandbox:** Default Chromium sandbox **works cleanly** in headless mode (no `--no-sandbox` flag required)
- **Horilla App Environment:** Completely untouched (`venv`, `requirements.txt`, DB, running server)

## Smoke Test Suite Results (`./scripts/run_browser_qa.sh`)
`7 passed in 6.41s`:

| Test | Status |
| --- | --- |
| `qa/playwright/test_health.py::test_health_endpoint[chromium]` | **PASSED** |
| `qa/playwright/test_liquid_glass.py::test_liquid_glass_stylesheet_served[chromium]` | **PASSED** |
| `qa/playwright/test_login.py::test_login_page_renders_cleanly[chromium]` | **PASSED** |
| `qa/playwright/test_responsive.py::test_login_responsive_no_overflow[desktop_1440x900]` | **PASSED** |
| `qa/playwright/test_responsive.py::test_login_responsive_no_overflow[laptop_1366x768]` | **PASSED** |
| `qa/playwright/test_responsive.py::test_login_responsive_no_overflow[tablet_768x1024]` | **PASSED** |
| `qa/playwright/test_responsive.py::test_login_responsive_no_overflow[mobile_390x844]` | **PASSED** |

## Captured Screenshots (`/root/projects/horilla-hr/qa/playwright/artifacts/`)
- `login_desktop_1440x900.png` (32 KB)
- `login_laptop_1366x768.png` (31 KB)
- `login_tablet_768x1024.png` (30 KB)
- `login_mobile_390x844.png` (24 KB)
- `last_run.log`

## Remaining Issues
- None for Playwright installation. The environment is ready for authenticated local Chromium visual regression testing across Liquid Glass Wave 1 and upcoming waves.
