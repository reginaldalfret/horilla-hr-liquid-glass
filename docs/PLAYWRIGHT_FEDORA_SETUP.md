# Playwright Setup Guide — Fedora 45 WSL2

## Isolated Installation Layout
| Component | Location / Version |
| --- | --- |
| Isolated Python Venv | `/root/.venvs/horilla-playwright` (`Python 3.12.16`) |
| Horilla App Venv (untouched) | `/root/projects/horilla-hr/venv` |
| Browser Cache | `/root/.cache/ms-playwright` |
| Playwright | `1.66.1` |
| Pytest / pytest-playwright | `9.2.0` / `0.10.0` |
| Chromium | Chrome for Testing `161.0.8219.4` (`chromium-1260` + `chromium_headless_shell-1260` + `ffmpeg-1013`) |
| QA Suite Directory | `/root/projects/horilla-hr/qa/playwright/` |
| Artifacts Directory | `/root/projects/horilla-hr/qa/playwright/artifacts/` (excluded via `.git/info/exclude`) |

## Fedora-Native Packages Installed (`dnf`)
Only missing runtime libraries reported by `ldd` were installed:
- `nspr`, `nss` (plus `nss-softokn`, `nss-softokn-freebl`, `nss-sysinit`, `nss-util`)
- `at-spi2-atk`, `at-spi2-core`, `atk`
- `dbus-libs`
- `cups-libs`, `cups-filesystem`
- `alsa-lib`
- `libXcomposite`, `libXdamage`, `libXrandr`, `libXi`, `libXtst`, `xprop`
- `avahi-libs`
- Already present: `libxkbcommon`, `mesa-libgbm`, `libatomic`

## Running Browser QA
```bash
cd /root/projects/horilla-hr
./scripts/run_browser_qa.sh
# Run specific tests:
./scripts/run_browser_qa.sh qa/playwright/test_health.py qa/playwright/test_login.py
```

- Runs headless Chromium **without** `--no-sandbox` (default sandbox works on Fedora 45 WSL2).
- Never restarts Horilla and never modifies Horilla's `requirements.txt` or database.
