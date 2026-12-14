import argparse
from pathlib import Path
import joblib
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.multioutput import MultiOutputRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBRegressor

from dataset_pipeline import FEATURE_COLUMNS, TARGET_COLUMNS, load_and_clean_dataset, subject_level_split
from evaluate_models import evaluate_predictions


def train(dataset_path: Path, output_path: Path, model_type: str = "xgboost") -> None:
    df = load_and_clean_dataset(dataset_path)
    available_targets = [c for c in TARGET_COLUMNS if c in df.columns]
    if not available_targets:
        raise ValueError("No target measurement columns found in dataset.")

    df = df.dropna(subset=available_targets).reset_index(drop=True)
    train_df, val_df, test_df = subject_level_split(df)

    X_train = train_df[FEATURE_COLUMNS].to_numpy()
    y_train = train_df[available_targets].to_numpy()
    X_val = val_df[FEATURE_COLUMNS].to_numpy()
    y_val = val_df[available_targets].to_numpy()
    X_test = test_df[FEATURE_COLUMNS].to_numpy()
    y_test = test_df[available_targets].to_numpy()

    if model_type == "random_forest":
        regressor = RandomForestRegressor(n_estimators=250, max_depth=14, random_state=42, n_jobs=-1)
    else:
        regressor = MultiOutputRegressor(
            XGBRegressor(
                n_estimators=250,
                max_depth=5,
                learning_rate=0.05,
                subsample=0.85,
                random_state=42,
            )
        )

    pipeline = Pipeline([
        ("scaler", StandardScaler()),
        ("regressor", regressor),
    ])
    pipeline.fit(X_train, y_train)

    print("\n--- Validation Set Evaluation (Unseen Subjects) ---")
    evaluate_predictions(val_df, y_val, pipeline.predict(X_val), available_targets)

    print("\n--- Held-out Test Set Evaluation (Unseen Subjects) ---")
    evaluate_predictions(test_df, y_test, pipeline.predict(X_test), available_targets)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {
            "model": pipeline,
            "features": FEATURE_COLUMNS,
            "targets": available_targets,
            "model_type": model_type,
        },
        output_path,
    )
    print(f"\nSaved trained model bundle to: {output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train SmartTailor 360 measurement regression model.")
    parser.add_argument("--dataset", type=Path, default=Path("backend/ml/data/measurements_dataset.csv"))
    parser.add_argument("--output", type=Path, default=Path("backend/ml/artifacts/measurement_regressor.joblib"))
    parser.add_argument("--model", choices=["xgboost", "random_forest"], default="xgboost")
    args = parser.parse_args()
    train(args.dataset, args.output, args.model)
