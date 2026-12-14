from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, root_mean_squared_error
from sklearn.multioutput import MultiOutputRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBRegressor

DATA_DIR = Path(__file__).resolve().parent / "data" / "bodym"
ARTIFACT_PATH = Path(__file__).resolve().parent / "artifacts" / "measurement_regressor.joblib"

FEATURES = ["gender_male", "height_cm", "weight_kg", "bmi"]

BODYM_TO_TARGET = {
    "chest": "chest_circumference",
    "waist": "waist_circumference",
    "hip": "hip_circumference",
    "shoulder-breadth": "shoulder_width",
    "arm-length": "sleeve_length",
    "bicep": "arm_circumference",
    "shoulder-to-crotch": "shirt_length",
    "thigh": "thigh_circumference",
    "leg-length": "inseam",
}
TARGETS = list(BODYM_TO_TARGET.values())


def load_bodym_split(split_name: str) -> pd.DataFrame:
    meta = pd.read_csv(DATA_DIR / split_name / "hwg_metadata.csv")
    meas = pd.read_csv(DATA_DIR / split_name / "measurements.csv")
    df = pd.merge(meta, meas, on="subject_id", how="inner")
    df = df.dropna(subset=["gender", "height_cm", "weight_kg"] + list(BODYM_TO_TARGET.keys())).copy()
    df["gender"] = df["gender"].str.lower().str.strip()
    df = df[df["gender"].isin(["male", "female"])]
    df["gender_male"] = (df["gender"] == "male").astype(float)
    df["bmi"] = df["weight_kg"] / ((df["height_cm"] / 100.0) ** 2)
    df = df.rename(columns=BODYM_TO_TARGET)
    return df.reset_index(drop=True)


def evaluate_split(name: str, df: pd.DataFrame, model: Pipeline) -> dict:
    X = df[FEATURES].to_numpy()
    y_true = df[TARGETS].to_numpy()
    y_pred = model.predict(X)
    print(f"\n=== {name} (n={len(df)} unseen subjects) ===")
    metrics = {}
    for idx, t in enumerate(TARGETS):
        mae = float(mean_absolute_error(y_true[:, idx], y_pred[:, idx]))
        rmse = float(root_mean_squared_error(y_true[:, idx], y_pred[:, idx]))
        metrics[t] = {"mae_cm": round(mae, 2), "rmse_cm": round(rmse, 2)}
        print(f"  {t:<22} | MAE: {mae:.2f} cm | RMSE: {rmse:.2f} cm")
    overall_mae = float(mean_absolute_error(y_true, y_pred))
    print(f"  Overall Mean MAE: {overall_mae:.2f} cm")
    for g in ("male", "female"):
        m = (df["gender"] == g).to_numpy()
        if m.sum() > 0:
            print(f"  [{g:<6}] MAE: {mean_absolute_error(y_true[m], y_pred[m]):.2f} cm (n={m.sum()})")
    return metrics


def main():
    train_df = load_bodym_split("train")
    test_a = load_bodym_split("testA")
    test_b = load_bodym_split("testB")

    # Verify zero subject overlap across splits
    train_ids = set(train_df["subject_id"])
    assert len(train_ids & set(test_a["subject_id"])) == 0
    assert len(train_ids & set(test_b["subject_id"])) == 0
    print(f"Loaded Amazon BodyM: train={len(train_df)}, testA={len(test_a)}, testB={len(test_b)} (0 subject overlap)")

    X_train = train_df[FEATURES].to_numpy()
    y_train = train_df[TARGETS].to_numpy()

    xgb_pipe = Pipeline([
        ("scaler", StandardScaler()),
        ("regressor", MultiOutputRegressor(
            XGBRegressor(n_estimators=220, max_depth=4, learning_rate=0.05, subsample=0.85, random_state=42)
        )),
    ])
    xgb_pipe.fit(X_train, y_train)

    rf_pipe = Pipeline([
        ("scaler", StandardScaler()),
        ("regressor", RandomForestRegressor(n_estimators=200, max_depth=12, random_state=42, n_jobs=-1)),
    ])
    rf_pipe.fit(X_train, y_train)

    print("\n--- XGBoost on Amazon BodyM ---")
    xgb_a = evaluate_split("testA", test_a, xgb_pipe)
    xgb_b = evaluate_split("testB", test_b, xgb_pipe)

    print("\n--- Random Forest on Amazon BodyM ---")
    evaluate_split("testA", test_a, rf_pipe)
    evaluate_split("testB", test_b, rf_pipe)

    ARTIFACT_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {
            "model": xgb_pipe,
            "features": FEATURES,
            "targets": TARGETS,
            "model_type": "xgboost_bodym",
            "dataset": "Amazon BodyM (train/testA/testB)",
            "train_subjects": len(train_df),
            "testA_metrics": xgb_a,
            "testB_metrics": xgb_b,
        },
        ARTIFACT_PATH,
    )
    print(f"\nSaved trained model to {ARTIFACT_PATH}")


if __name__ == "__main__":
    main()
