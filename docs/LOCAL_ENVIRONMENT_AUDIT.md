# Local Environment Audit — Fedora 45 WSL

| Component | Detected Value | Notes |
| --- | --- | --- |
| OS | Fedora Linux 45 (WSL) | `VARIANT_ID=wsl` |
| WSL / Kernel | WSL 3.0.5.0 / `6.18.33.1-microsoft-standard-WSL2+` | WSL2 confirmed |
| WSL Networking | `networkingMode=mirrored` | `.wslconfig` |
| Systemd | Enabled (`PID 1 = systemd`) | Native service management works |
| CPU / RAM / Swap | 6 cores / 3.5 GiB RAM / 8.0 GiB Swap | |
| Disk Free (`/`) | ~890 GiB free | Linux ext4 filesystem |
| System Python | Python `3.15.0` | **Not supported** by Horilla (`spacy` requires `<3.15`) |
| Project Python | Python `3.12.16` (`./venv`) | Installed side-by-side; system Python untouched |
| Git | `2.56.1` | |
| Repository | `https://github.com/horilla/horilla-hr.git` | Branch `2.0`, commit `88db5fc9a` |
| PostgreSQL | `18.3` (`libpq-devel 18.4`) | Bound to `127.0.0.1:5432` only; `scram-sha-256` |
| Cache | Valkey `9.1.5` + `valkey-compat-redis` | Fedora 45 drop-in replacement for `redis`; bound to `127.0.0.1:6379` |
| gettext | GNU gettext-tools `1.0` (`msgfmt`) | Used for `compilemessages` |
| Core Python Packages | `Django 5.2.20`, `psycopg2-binary 2.9.13`, `django-redis 5.4.0`, `redis 8.2.1`, `spacy 3.8.21`, `en_core_web_sm 3.8.0`, `APScheduler 3.11.3`, `cryptography 50.0.2`, `gunicorn 23.0.0` | `pip check`: No broken requirements |
| Port 8000 | Occupied by Windows service `DailyGurusPriceList` | Left untouched per user instruction |
| Horilla Port | `8001` | Bound to `0.0.0.0:8001`; accessible from Windows |

## Security Controls Verified
- `.env` permissions set to `600` (`-rw-------`).
- `.env` verified ignored by Git (`.gitignore:106`).
- Temporary `.local_secrets` directory deleted after `.env` generation.
- PostgreSQL (`5432`) and Valkey (`6379`) listen on loopback only — not exposed to Windows network.
- `horilla_user` has least-privilege access to `horilla_db` (no `CREATEDB` / superuser).
- Single-instance scheduler enforced in `scripts/start.sh`.
- Upstream source code was not modified.
