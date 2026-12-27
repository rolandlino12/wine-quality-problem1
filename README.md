# Wine Quality Predictor — Flask, Docker, and Heroku Deployment

A production-ready **Flask** web application that serves a trained **Scikit-learn Linear Regression** model to predict red wine quality on a `0–10` scale from 11 physicochemical features, containerized with **Docker** and configured for **Heroku Container Stack** deployment.

## Project Links

- **GitHub Repository**: https://github.com/rolandlino12/wine-quality-problem1
- **Executed Jupyter Notebook**: https://github.com/rolandlino12/wine-quality-problem1/blob/main/Wine_Quality_Problem_1.ipynb
- **Heroku Deployment**: Pending hosting plan approval (container stack configured via `Dockerfile` and `heroku.yml`)

---

## Project Overview

This project completes Problem 1 of the Machine Learning / MLOps assignment:

- **Web Application (`app.py`)**: Loads the pre-trained `model.pkl` Linear Regression model and serves a responsive wine-themed HTML interface (`GET /`), prediction endpoint (`POST /predict`, supporting both HTML form submissions and JSON API requests), and health check endpoint (`GET /health`).
- **Reproducible Training (`train_model.py`)**: Reproduces the exact training pipeline from `Wine_Quality_Problem_1.ipynb` without overwriting `model.pkl` unless `--overwrite-model` is explicitly passed.
- **Containerization (`Dockerfile`, `.dockerignore`, `heroku.yml`)**: Lightweight Python 3.13 slim container running Gunicorn as a non-root user and honoring Heroku's dynamic `$PORT` environment variable.
- **Automated Testing (`tests/test_app.py`)**: 14 `pytest` test cases validating routes, model loading, exact inference parity, input validation, and output clamping.

---

## Dataset Source

- **Dataset**: UCI Machine Learning Repository — *Wine Quality (Red Wine)* (`winequality-red.csv`, semicolon-separated).
- **Observations**: `1,599` rows, `12` columns (`11` numerical physicochemical input features + `1` target column `quality`), `0` missing values. All `1,599` original rows (including `240` duplicate rows) are retained, matching `Wine_Quality_Problem_1.ipynb`.
- **Citation**: Cortez, P., Cerdeira, A., Almeida, F., Matos, T., & Reis, J. (2009). Modeling wine preferences by data mining from physicochemical properties. *Decision Support Systems, 47*(4), 547–553. https://doi.org/10.1016/j.dss.2009.05.016

---

## Machine Learning Algorithm

- **Model**: `sklearn.linear_model.LinearRegression`
- **Train / Test Split**: 80% training (`1,279` samples) / 20% testing (`320` samples), `random_state=42`.
- **Input Format**: Single-row `pandas.DataFrame` with exact feature names in the exact training order.
- **Output Handling**: Displayed rounded to two decimal places and constrained to `[0.00, 10.00]` if an extreme input produces an out-of-range linear extrapolation, while preserving the raw float prediction for testing and documentation.

### Input Features (Exact Order)

| # | Feature Name | Unit | Typical Range (Dataset) | Example Value |
|---:|---|---|---:|---:|
| 1 | `fixed acidity` | g/dm³ | 4.6 – 15.9 | 7.4 |
| 2 | `volatile acidity` | g/dm³ | 0.12 – 1.58 | 0.70 |
| 3 | `citric acid` | g/dm³ | 0.00 – 1.00 | 0.00 |
| 4 | `residual sugar` | g/dm³ | 0.9 – 15.5 | 1.9 |
| 5 | `chlorides` | g/dm³ | 0.012 – 0.611 | 0.076 |
| 6 | `free sulfur dioxide` | mg/dm³ | 1 – 72 | 11 |
| 7 | `total sulfur dioxide` | mg/dm³ | 6 – 289 | 34 |
| 8 | `density` | g/cm³ | 0.99007 – 1.00369 | 0.9978 |
| 9 | `pH` | scale | 2.74 – 4.01 | 3.51 |
| 10 | `sulphates` | g/dm³ | 0.33 – 2.00 | 0.56 |
| 11 | `alcohol` | % vol | 8.4 – 14.9 | 9.4 |

---

## Model Evaluation Results (Actual Execution)

Obtained by running `.venv/bin/python train_model.py` on `winequality-red.csv` (matching `Wine_Quality_Problem_1.ipynb`):

| Metric | Value |
|---|---:|
| **MAE** (Mean Absolute Error) | `0.5035` |
| **MSE** (Mean Squared Error) | `0.3900` |
| **RMSE** (Root Mean Squared Error) | `0.6245` |
| **R²** (Coefficient of Determination) | `0.4032` |
| **Model Intercept** | `14.355105195761777` |

### Verified Runtime Environment

- **Python**: `3.13.18`
- **Flask**: `3.1.2`
- **Gunicorn**: `23.0.0`
- **Scikit-learn**: `1.6.1`
- **NumPy**: `2.4.6`
- **Pandas**: `2.2.3`
- **SciPy**: `1.18.1`
- **Joblib**: `1.6.0`
- **pytest**: `8.3.5` (dev/test only)

---

## Project Directory Structure

```text
wine-quality-problem1/
├── app.py                          # Flask application (/, /predict, /health)
├── train_model.py                  # Reproducible training & evaluation script
├── model.pkl                       # Original pre-trained LinearRegression model (preserved)
├── winequality-red.csv             # UCI Red Wine Quality dataset (preserved)
├── Wine_Quality_Problem_1.ipynb    # Original Google Colab notebook (preserved)
├── requirements.txt                # Production dependencies
├── requirements-dev.txt            # Development & testing dependencies
├── pytest.ini                      # Pytest configuration
├── Dockerfile                      # Production container definition
├── .dockerignore                   # Excludes dev/training files from image
├── heroku.yml                      # Heroku container stack manifest
├── .gitignore                      # Git ignore rules
├── templates/
│   └── index.html                  # Responsive wine-themed UI
├── static/
│   └── style.css                   # Burgundy, cream & white stylesheet
├── tests/
│   └── test_app.py                 # 14 automated pytest tests
├── documentation/
│   ├── local_test_log.txt          # Actual local execution & verification log
│   └── troubleshooting.md          # Actual issues encountered & resolutions
└── README.md                       # Project documentation
```

---

## Local Setup Instructions

1. **Create and activate a Python 3.13 virtual environment:**

   ```bash
   python3.13 -m venv .venv
   source .venv/bin/activate
   ```

2. **Install dependencies:**

   ```bash
   pip install -r requirements-dev.txt
   ```

3. **Run automated tests:**

   ```bash
   pytest -v
   ```

4. **Run the training/evaluation script (preserves existing `model.pkl`):**

   ```bash
   python train_model.py
   ```

   To explicitly overwrite `model.pkl` with a freshly trained model:

   ```bash
   python train_model.py --overwrite-model
   ```

5. **Start the application locally with Gunicorn (recommended) or Flask:**

   ```bash
   gunicorn --bind 0.0.0.0:8000 --workers 2 --threads 2 app:app
   # or for local development:
   python app.py
   ```

   Open `http://localhost:8000` in your browser, or check `http://localhost:8000/health`.

---

## Example Prediction (Verified Locally)

Submitting the example wine sample (`fixed acidity=7.4`, `volatile acidity=0.70`, `citric acid=0.00`, `residual sugar=1.9`, `chlorides=0.076`, `free sulfur dioxide=11`, `total sulfur dioxide=34`, `density=0.9978`, `pH=3.51`, `sulphates=0.56`, `alcohol=9.4`) to the running Gunicorn server at `POST http://127.0.0.1:8000/predict`:

- **Raw Model Prediction**: `5.0483449478604285`
- **Displayed Prediction**: `5.05 / 10` (`Average Quality`)
- **Direct `model.pkl` Inference**: `5.048345` (`5.05 / 10`) — exact match.

Example `curl` request:

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "fixed acidity": 7.4,
    "volatile acidity": 0.70,
    "citric acid": 0.00,
    "residual sugar": 1.9,
    "chlorides": 0.076,
    "free sulfur dioxide": 11,
    "total sulfur dioxide": 34,
    "density": 0.9978,
    "pH": 3.51,
    "sulphates": 0.56,
    "alcohol": 9.4
  }'
```

---

## Docker Build and Run Commands (Verified Locally)

Verified locally with **Docker Desktop 29.10.2 (`linux/aarch64`)** using `python:3.13.18-slim`:

- **Image**: `wine-quality-predictor:latest` (ID: `5de1e02a8e26`)
- **Size**: `706MB` disk usage (`152MB` compressed content size)
- **Container User**: Non-root `appuser` (`uid=1000`)
- **Server**: Gunicorn `23.0.0` (`2` `gthread` workers listening on `0.0.0.0:8000`)
- **Verified Endpoints**: `GET /` (`200`), `GET /health` (`200`), `POST /predict` valid example wine (`200` → `5.05 / 10`, raw `5.0483449478604285`), and invalid/missing/non-finite inputs (`400`).

```bash
# Build the production Docker image
docker build -t wine-quality-predictor:latest .

# Run the container in detached mode on port 8000
docker run -d --name wine-quality-predictor -p 8000:8000 -e PORT=8000 wine-quality-predictor:latest

# Inspect container status and Gunicorn logs
docker ps
docker logs wine-quality-predictor

# Verify health endpoint inside the running container
curl http://localhost:8000/health
```

See [documentation/docker_build_log.txt](documentation/docker_build_log.txt), [documentation/docker_test_log.txt](documentation/docker_test_log.txt), and the browser verification screenshots in `documentation/screenshots/` (`01_homepage.png`, `02_prediction_result.png`, `03_health_endpoint.png`).

If `python:3.13.18-slim` is unavailable on another registry mirror, update line 4 of `Dockerfile` to `FROM python:3.13-slim` and rebuild.

---

## Heroku Container Deployment Instructions

This project uses **Heroku's Container Stack** (via `Dockerfile` and `heroku.yml`), not the standard Python buildpack.

### Option A: Heroku CLI Container Registry

```bash
# 1. Authenticate with Heroku and the Container Registry
heroku login
heroku container:login

# 2. Create a Heroku app and set its stack to container
heroku create <your-unique-heroku-app-name>
heroku stack:set container -a <your-unique-heroku-app-name>

# 3. Build, push, and release the web container
heroku container:push web -a <your-unique-heroku-app-name>
heroku container:release web -a <your-unique-heroku-app-name>

# 4. Verify live endpoints
heroku open -a <your-unique-heroku-app-name>
curl https://<your-unique-heroku-app-name>.herokuapp.com/health
```

### Option B: Git Push with `heroku.yml`

```bash
heroku create <your-unique-heroku-app-name>
heroku stack:set container -a <your-unique-heroku-app-name>
git push heroku main
```

---

## GitHub Submission Instructions

```bash
# 1. Review tracked files (ensure .venv/ and secrets are excluded)
git status

# 2. Stage and commit your work
git add .
git commit -m "Complete Wine Quality Predictor Flask app, tests, Docker, and Heroku config"

# 3. Connect to your GitHub repository and push
git remote add origin https://github.com/<your-username>/<your-repo-name>.git
git branch -M main
git push -u origin main
```

---

## Troubleshooting

See [documentation/troubleshooting.md](documentation/troubleshooting.md) for actual errors encountered during setup and verification, their root causes, and corrective actions, and [documentation/local_test_log.txt](documentation/local_test_log.txt) for raw local test outputs.
