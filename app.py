"""Flask web application for Red Wine Quality Prediction using Linear Regression."""

from __future__ import annotations

import math
import os
import pickle
from pathlib import Path
from typing import Any

import pandas as pd
from flask import Flask, jsonify, render_template, request

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = Path(os.environ.get("MODEL_PATH", BASE_DIR / "model.pkl"))

# Exact 11 features in the order expected by the trained LinearRegression model
FEATURE_SPECS: list[dict[str, Any]] = [
    {
        "name": "fixed acidity",
        "field_id": "fixed_acidity",
        "label": "Fixed Acidity",
        "unit": "g/dm³",
        "placeholder": "e.g. 7.4",
        "example": 7.4,
        "hint": "Tartaric acid content (typical: 4.6 – 15.9)",
    },
    {
        "name": "volatile acidity",
        "field_id": "volatile_acidity",
        "label": "Volatile Acidity",
        "unit": "g/dm³",
        "placeholder": "e.g. 0.70",
        "example": 0.70,
        "hint": "Acetic acid content (typical: 0.12 – 1.58)",
    },
    {
        "name": "citric acid",
        "field_id": "citric_acid",
        "label": "Citric Acid",
        "unit": "g/dm³",
        "placeholder": "e.g. 0.00",
        "example": 0.00,
        "hint": "Adds freshness and flavor (typical: 0.00 – 1.00)",
    },
    {
        "name": "residual sugar",
        "field_id": "residual_sugar",
        "label": "Residual Sugar",
        "unit": "g/dm³",
        "placeholder": "e.g. 1.9",
        "example": 1.9,
        "hint": "Sugar remaining after fermentation (typical: 0.9 – 15.5)",
    },
    {
        "name": "chlorides",
        "field_id": "chlorides",
        "label": "Chlorides",
        "unit": "g/dm³",
        "placeholder": "e.g. 0.076",
        "example": 0.076,
        "hint": "Salt content in the wine (typical: 0.012 – 0.611)",
    },
    {
        "name": "free sulfur dioxide",
        "field_id": "free_sulfur_dioxide",
        "label": "Free Sulfur Dioxide",
        "unit": "mg/dm³",
        "placeholder": "e.g. 11",
        "example": 11.0,
        "hint": "Prevents microbial growth (typical: 1 – 72)",
    },
    {
        "name": "total sulfur dioxide",
        "field_id": "total_sulfur_dioxide",
        "label": "Total Sulfur Dioxide",
        "unit": "mg/dm³",
        "placeholder": "e.g. 34",
        "example": 34.0,
        "hint": "Free + bound SO₂ forms (typical: 6 – 289)",
    },
    {
        "name": "density",
        "field_id": "density",
        "label": "Density",
        "unit": "g/cm³",
        "placeholder": "e.g. 0.9978",
        "example": 0.9978,
        "hint": "Close to water density (typical: 0.990 – 1.004)",
    },
    {
        "name": "pH",
        "field_id": "ph",
        "label": "pH",
        "unit": "scale",
        "placeholder": "e.g. 3.51",
        "example": 3.51,
        "hint": "Acidity level on 0–14 scale (typical: 2.74 – 4.01)",
    },
    {
        "name": "sulphates",
        "field_id": "sulphates",
        "label": "Sulphates",
        "unit": "g/dm³",
        "placeholder": "e.g. 0.56",
        "example": 0.56,
        "hint": "Antimicrobial and antioxidant additive (typical: 0.33 – 2.00)",
    },
    {
        "name": "alcohol",
        "field_id": "alcohol",
        "label": "Alcohol",
        "unit": "% vol",
        "placeholder": "e.g. 9.4",
        "example": 9.4,
        "hint": "Percent alcohol content (typical: 8.4 – 14.9)",
    },
]

FEATURE_NAMES: list[str] = [spec["name"] for spec in FEATURE_SPECS]
EXAMPLE_VALUES: dict[str, float] = {
    spec["name"]: spec["example"] for spec in FEATURE_SPECS
}


def load_model(model_path: Path = MODEL_PATH) -> Any:
    """Load the serialized Scikit-learn Linear Regression model from disk."""
    with open(model_path, "rb") as model_file:
        return pickle.load(model_file)


app = Flask(__name__)

try:
    model = load_model(MODEL_PATH)
    MODEL_LOAD_ERROR: str | None = None
except Exception as exc:  # pragma: no cover - defensive startup guard
    model = None
    MODEL_LOAD_ERROR = str(exc)


def parse_and_validate_features(
    raw_input: dict[str, Any],
) -> tuple[dict[str, float], list[str], dict[str, str]]:
    """Validate all 11 numerical features.

    Rejects missing, empty, boolean, non-numerical, and non-finite (NaN/Inf) values.
    Returns (validated_values, error_messages, field_errors).
    """
    validated: dict[str, float] = {}
    errors: list[str] = []
    field_errors: dict[str, str] = {}

    for spec in FEATURE_SPECS:
        name = spec["name"]
        label = spec["label"]
        field_id = spec["field_id"]

        # Accept either exact feature name (e.g. "fixed acidity") or field_id (e.g. "fixed_acidity")
        if name in raw_input:
            raw_val = raw_input[name]
        elif field_id in raw_input:
            raw_val = raw_input[field_id]
        else:
            msg = f"{label} is required."
            errors.append(msg)
            field_errors[name] = msg
            continue

        if raw_val is None or isinstance(raw_val, bool):
            msg = f"{label} must be a valid number."
            errors.append(msg)
            field_errors[name] = msg
            continue

        if isinstance(raw_val, str):
            cleaned = raw_val.strip()
            if cleaned == "":
                msg = f"{label} is required."
                errors.append(msg)
                field_errors[name] = msg
                continue
            try:
                value = float(cleaned)
            except ValueError:
                msg = f"{label} must be a valid numerical value (received '{raw_val}')."
                errors.append(msg)
                field_errors[name] = msg
                continue
        else:
            try:
                value = float(raw_val)
            except (TypeError, ValueError):
                msg = f"{label} must be a valid numerical value."
                errors.append(msg)
                field_errors[name] = msg
                continue

        if not math.isfinite(value):
            msg = f"{label} must be a finite number (NaN and Infinity are not allowed)."
            errors.append(msg)
            field_errors[name] = msg
            continue

        validated[name] = value

    return validated, errors, field_errors


def predict_quality(validated_features: dict[str, float]) -> dict[str, Any]:
    """Run inference using a Pandas DataFrame with the exact trained feature names."""
    if model is None:
        raise RuntimeError(f"Model is not loaded: {MODEL_LOAD_ERROR}")

    input_df = pd.DataFrame(
        [[validated_features[col] for col in FEATURE_NAMES]],
        columns=FEATURE_NAMES,
    )
    raw_prediction = float(model.predict(input_df)[0])
    constrained_prediction = max(0.0, min(10.0, raw_prediction))
    was_constrained = not math.isclose(raw_prediction, constrained_prediction)

    if constrained_prediction >= 7.0:
        quality_label = "High Quality"
    elif constrained_prediction >= 5.5:
        quality_label = "Above Average"
    elif constrained_prediction >= 4.5:
        quality_label = "Average Quality"
    else:
        quality_label = "Below Average"

    return {
        "raw_prediction": raw_prediction,
        "prediction": constrained_prediction,
        "formatted_prediction": f"{constrained_prediction:.2f}",
        "formatted_raw_prediction": f"{raw_prediction:.2f}",
        "was_constrained": was_constrained,
        "quality_label": quality_label,
        "percentage": round((constrained_prediction / 10.0) * 100.0, 1),
    }


def _wants_json_response() -> bool:
    """Return True when the client explicitly sends or prefers JSON."""
    if request.is_json:
        return True
    best = request.accept_mimetypes.best_match(["application/json", "text/html"])
    return (
        best == "application/json"
        and request.accept_mimetypes[best] > request.accept_mimetypes["text/html"]
    )


@app.route("/", methods=["GET"])
def index():
    """Display the wine quality prediction form."""
    return render_template(
        "index.html",
        feature_specs=FEATURE_SPECS,
        example_values=EXAMPLE_VALUES,
        form_values={},
        prediction_result=None,
        errors=[],
        field_errors={},
    )


@app.route("/predict", methods=["POST"])
def predict():
    """Validate user input and return the predicted wine quality."""
    if request.is_json:
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return (
                jsonify(
                    {
                        "status": "error",
                        "errors": ["Request body must be a valid JSON object."],
                    }
                ),
                400,
            )
        raw_input: dict[str, Any] = payload
    else:
        raw_input = request.form.to_dict()

    # Preserve submitted string values to re-populate form fields on render
    form_values = {
        spec["name"]: str(
            raw_input.get(spec["name"], raw_input.get(spec["field_id"], ""))
        )
        for spec in FEATURE_SPECS
    }

    validated, errors, field_errors = parse_and_validate_features(raw_input)

    if errors:
        if _wants_json_response():
            return (
                jsonify(
                    {
                        "status": "error",
                        "errors": errors,
                        "field_errors": field_errors,
                    }
                ),
                400,
            )
        return (
            render_template(
                "index.html",
                feature_specs=FEATURE_SPECS,
                example_values=EXAMPLE_VALUES,
                form_values=form_values,
                prediction_result=None,
                errors=errors,
                field_errors=field_errors,
            ),
            400,
        )

    try:
        result = predict_quality(validated)
    except Exception as exc:
        err_msg = f"Prediction failed: {exc}"
        if _wants_json_response():
            return jsonify({"status": "error", "errors": [err_msg]}), 500
        return (
            render_template(
                "index.html",
                feature_specs=FEATURE_SPECS,
                example_values=EXAMPLE_VALUES,
                form_values=form_values,
                prediction_result=None,
                errors=[err_msg],
                field_errors={},
            ),
            500,
        )

    if _wants_json_response():
        return (
            jsonify(
                {
                    "status": "success",
                    "predicted_quality": round(result["prediction"], 2),
                    "formatted_prediction": result["formatted_prediction"],
                    "raw_prediction": result["raw_prediction"],
                    "was_constrained": result["was_constrained"],
                    "quality_label": result["quality_label"],
                    "features": validated,
                }
            ),
            200,
        )

    return render_template(
        "index.html",
        feature_specs=FEATURE_SPECS,
        example_values=EXAMPLE_VALUES,
        form_values=form_values,
        prediction_result=result,
        errors=[],
        field_errors={},
    )


@app.route("/health", methods=["GET"])
def health():
    """Return JSON health status of the application and loaded model."""
    is_healthy = model is not None
    payload = {
        "status": "healthy" if is_healthy else "unhealthy",
        "model_loaded": is_healthy,
        "model_type": type(model).__name__ if is_healthy else None,
        "expected_features": len(FEATURE_NAMES),
    }
    if not is_healthy:
        payload["error"] = MODEL_LOAD_ERROR
    return jsonify(payload), (200 if is_healthy else 503)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    app.run(host="0.0.0.0", port=port, debug=False)
