import pathlib
import pytest

BASE_URL = "http://localhost:8001"
ARTIFACTS_DIR = pathlib.Path(__file__).parent / "artifacts"
ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)


@pytest.fixture(scope="session")
def base_url() -> str:
    return BASE_URL


@pytest.fixture(scope="session")
def artifacts_dir() -> pathlib.Path:
    return ARTIFACTS_DIR
