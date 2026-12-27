"""Reproducible training and evaluation script for the Red Wine Quality Linear Regression model.

Consistent with Wine_Quality_Problem_1.ipynb:
- Reads winequality-red.csv with semicolon separation
- Retains all original 1,599 rows
- Uses all 11 physicochemical features and 'quality' as target
- 80/20 train-test split with random_state=42
- Scikit-learn LinearRegression
- Preserves existing model.pkl unless --overwrite-model is explicitly passed
"""

from __future__ import annotations

import argparse
import pickle
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DATASET = BASE_DIR / "winequality-red.csv"
DEFAULT_MODEL_PATH = BASE_DIR / "model.pkl"

FEATURE_COLUMNS = [
    "fixed acidity",
    "volatile acidity",
    "citric acid",
    "residual sugar",
    "chlorides",
    "free sulfur dioxide",
    "total sulfur dioxide",
    "density",
    "pH",
    "sulphates",
    "alcohol",
]
TARGET_COLUMN = "quality"


def train_and_evaluate(
    dataset_path: Path = DEFAULT_DATASET,
    model_path: Path = DEFAULT_MODEL_PATH,
    overwrite_model: bool = False,
) -> dict[str, float]:
    """Train LinearRegression on the red wine dataset and print evaluation metrics."""
    df = pd.read_csv(dataset_path, sep=";")

    X = df[FEATURE_COLUMNS]
    y = df[TARGET_COLUMN]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
    )

    model = LinearRegression()
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)

    mae = float(mean_absolute_error(y_test, y_pred))
    mse = float(mean_squared_error(y_test, y_pred))
    rmse = float(np.sqrt(mse))
    r2 = float(r2_score(y_test, y_pred))

    print(f"Dataset shape: {df.shape}")
    print(f"Training samples: {len(X_train)} | Testing samples: {len(X_test)}")
    print("-" * 45)
    print("Linear Regression Model Performance")
    print("-" * 45)
    print(f"MAE  (Mean Absolute Error):      {mae:.4f}")
    print(f"MSE  (Mean Squared Error):       {mse:.4f}")
    print(f"RMSE (Root Mean Squared Error):  {rmse:.4f}")
    print(f"R²   (Coefficient of Determ.):   {r2:.4f}")
    print("-" * 45)

    if model_path.exists() and not overwrite_model:
        print(
            f"Existing model preserved at '{model_path}'. "
            "Pass --overwrite-model to replace it."
        )
    elif overwrite_model or not model_path.exists():
        with open(model_path, "wb") as model_file:
            pickle.dump(model, model_file)
        print(f"Model saved to '{model_path}'.")

    return {"mae": mae, "mse": mse, "rmse": rmse, "r2": r2}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Train and evaluate the Red Wine Quality Linear Regression model."
    )
    parser.add_argument(
        "--dataset",
        type=Path,
        default=DEFAULT_DATASET,
        help="Path to winequality-red.csv (default: ./winequality-red.csv)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_MODEL_PATH,
        help="Target path for serialized model (default: ./model.pkl)",
    )
    parser.add_argument(
        "--overwrite-model",
        action="store_true",
        help="Explicitly overwrite existing model.pkl if it already exists.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    train_and_evaluate(
        dataset_path=args.dataset,
        model_path=args.output,
        overwrite_model=args.overwrite_model,
    )
