"""Automated pytest suite for the Wine Quality Predictor Flask application."""

from __future__ import annotations

import math
import pickle
from pathlib import Path

import pandas as pd
import pytest
from sklearn.linear_model import LinearRegression

from app import EXAMPLE_VALUES, FEATURE_NAMES, MODEL_PATH, app, predict_quality


@pytest.fixture()
def client():
    """Create a Flask test client."""
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def test_homepage_returns_200(client):
    """GET / returns HTTP 200 and renders the prediction form."""
    response = client.get("/")
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert "Wine Quality Predictor" in body
    assert "Machine Learning with Linear Regression" in body
    assert "Predict Wine Quality" in body


def test_health_endpoint_returns_200(client):
    """GET /health returns HTTP 200 with healthy JSON payload."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.get_json()
    assert data is not None
    assert data["status"] == "healthy"
    assert data["model_loaded"] is True
    assert data["model_type"] == "LinearRegression"
    assert data["expected_features"] == 11


def test_saved_model_loads_successfully():
    """model.pkl loads cleanly as a Scikit-learn LinearRegression with 11 features."""
    assert Path(MODEL_PATH).exists(), f"Expected model file at {MODEL_PATH}"
    with open(MODEL_PATH, "rb") as f:
        loaded_model = pickle.load(f)

    assert isinstance(loaded_model, LinearRegression)
    assert list(loaded_model.feature_names_in_) == FEATURE_NAMES
    assert len(loaded_model.coef_) == 11


def test_valid_wine_input_produces_prediction_form(client):
    """POST /predict with valid form data returns HTTP 200 and a formatted prediction."""
    form_data = {k: str(v) for k, v in EXAMPLE_VALUES.items()}
    response = client.post("/predict", data=form_data)
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert "prediction-result" in body
    assert "/ 10" in body


def test_valid_wine_input_produces_prediction_json(client):
    """POST /predict with valid JSON payload returns HTTP 200 and prediction metadata."""
    response = client.post("/predict", json=EXAMPLE_VALUES)
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "success"
    assert 0.0 <= data["predicted_quality"] <= 10.0
    assert isinstance(data["raw_prediction"], float)


def test_application_prediction_matches_direct_model_inference(client):
    """Application prediction matches direct model.predict() on the exact same sample."""
    with open(MODEL_PATH, "rb") as f:
        direct_model = pickle.load(f)

    sample_df = pd.DataFrame(
        [[EXAMPLE_VALUES[col] for col in FEATURE_NAMES]],
        columns=FEATURE_NAMES,
    )
    direct_raw = float(direct_model.predict(sample_df)[0])

    # Verify JSON endpoint raw prediction matches direct inference
    json_resp = client.post("/predict", json=EXAMPLE_VALUES)
    assert json_resp.status_code == 200
    json_data = json_resp.get_json()
    assert math.isclose(json_data["raw_prediction"], direct_raw, rel_tol=1e-9, abs_tol=1e-9)

    # Verify HTML form endpoint renders the exact formatted prediction
    form_resp = client.post(
        "/predict",
        data={k: str(v) for k, v in EXAMPLE_VALUES.items()},
    )
    assert form_resp.status_code == 200
    expected_display = f"{max(0.0, min(10.0, direct_raw)):.2f}"
    assert expected_display in form_resp.get_data(as_text=True)


def test_missing_input_is_rejected(client):
    """POST /predict rejects payloads missing one or more required features."""
    incomplete = {k: str(v) for k, v in EXAMPLE_VALUES.items()}
    del incomplete["alcohol"]

    form_resp = client.post("/predict", data=incomplete)
    assert form_resp.status_code == 400
    assert "Alcohol is required." in form_resp.get_data(as_text=True)

    json_resp = client.post("/predict", json=incomplete)
    assert json_resp.status_code == 400
    assert any("Alcohol" in err for err in json_resp.get_json()["errors"])


def test_invalid_numerical_input_is_rejected(client):
    """POST /predict rejects non-numerical input values."""
    bad_data = {k: str(v) for k, v in EXAMPLE_VALUES.items()}
    bad_data["pH"] = "not-a-number"

    form_resp = client.post("/predict", data=bad_data)
    assert form_resp.status_code == 400
    assert "pH must be a valid numerical value" in form_resp.get_data(as_text=True)

    json_resp = client.post("/predict", json=bad_data)
    assert json_resp.status_code == 400
    assert any("pH" in err for err in json_resp.get_json()["errors"])


@pytest.mark.parametrize("non_finite_value", ["nan", "NaN", "inf", "-inf", "Infinity"])
def test_non_finite_input_is_rejected(client, non_finite_value):
    """POST /predict rejects NaN and Infinity values."""
    bad_data = {k: str(v) for k, v in EXAMPLE_VALUES.items()}
    bad_data["density"] = non_finite_value

    form_resp = client.post("/predict", data=bad_data)
    assert form_resp.status_code == 400
    assert "finite number" in form_resp.get_data(as_text=True)

    json_resp = client.post("/predict", json=bad_data)
    assert json_resp.status_code == 400
    assert any("finite number" in err for err in json_resp.get_json()["errors"])


def test_extreme_prediction_is_constrained_while_preserving_raw():
    """Displayed prediction is constrained to [0, 10] while raw_prediction is preserved."""
    extreme_sample = dict(EXAMPLE_VALUES)
    extreme_sample["alcohol"] = 500.0
    result = predict_quality(extreme_sample)
    assert result["raw_prediction"] > 10.0
    assert result["prediction"] == 10.0
    assert result["was_constrained"] is True
    assert result["formatted_prediction"] == "10.00"
