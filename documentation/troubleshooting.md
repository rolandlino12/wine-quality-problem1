# Troubleshooting Log

This document records actual issues encountered during local setup, testing, and verification, along with their root causes and corrective actions.

---

## 1. `ModuleNotFoundError: No module named 'app'` when running `.venv/bin/pytest`

- **Observed Error**:
  ```text
  ERROR collecting tests/test_app.py
  tests/test_app.py:13: in <module>
      from app import EXAMPLE_VALUES, FEATURE_NAMES, MODEL_PATH, app, predict_quality
  E   ModuleNotFoundError: No module named 'app'
  ```
- **Cause**: Invoking the `pytest` console script directly (instead of `python -m pytest`) does not automatically prepend the project root directory to `sys.path`.
- **Corrective Action**: Added `pytest.ini` in the project root with:
  ```ini
  [pytest]
  pythonpath = .
  testpaths = tests
  ```
- **Verification**: Re-running `.venv/bin/pytest -v` discovered and passed all 14 tests in `1.20s`.

---

## 2. Slow Wheel Downloads During Dependency Installation

- **Observed Behavior**: `pip install -r requirements-dev.txt` appeared to stall for >2 minutes while downloading the 11.1 MB `scikit_learn-1.6.1` wheel sequentially.
- **Cause**: Slow download throughput (~25–50 KB/s) from PyPI on the local network connection made sequential `pip` downloads appear unresponsive.
- **Corrective Action**: Used `uv pip install --python .venv/bin/python -r requirements-dev.txt` for parallel wheel resolution and download. All 22 packages resolved in `365ms` and installed cleanly in `4m 14s` with exact pinned versions (`Flask==3.1.2`, `gunicorn==23.0.0`, `scikit-learn==1.6.1`, `numpy==2.4.6`, `pandas==2.2.3`, `scipy==1.18.1`, `pytest==8.3.5`).

---

## 3. Docker CLI / Daemon Initially Not Installed Locally (Resolved)

- **Observed Error**:
  ```text
  docker not found
  DOCKER_RUNNING=no
  ```
- **Cause**: Docker Desktop was not yet installed on the machine during the initial verification pass.
- **Corrective Action**: Installed and launched **Docker Desktop for Mac (Apple Silicon)** (`Docker version 29.10.2, build 57d3ebd`, engine `linux/aarch64`). Note that the CLI binary is located at `/Applications/Docker.app/Contents/Resources/bin/docker`.
- **Verification**:
  - `docker build -t wine-quality-predictor:latest .` succeeded in `55s` using `python:3.13.18-slim` (image ID `5de1e02a8e26`, `706MB` disk usage / `152MB` compressed).
  - `docker run -d --name wine-quality-predictor -p 8000:8000 -e PORT=8000 wine-quality-predictor:latest` started cleanly as non-root `appuser` (`uid=1000`) and passed all HTTP endpoint and browser UI checks.

---

## 4. `Flask.__version__` Deprecation Warning During Environment Check

- **Observed Warning**:
  ```text
  DeprecationWarning: The '__version__' attribute is deprecated and will be removed in Flask 3.2. Use feature detection or 'importlib.metadata.version("flask")' instead.
  ```
- **Cause**: Flask 3.1.2 deprecates accessing `flask.__version__` directly in favor of `importlib.metadata.version("flask")`.
- **Impact**: Informational warning only during our one-line version check; `app.py` does not access `flask.__version__`.
