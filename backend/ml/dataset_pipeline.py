from pathlib import Path
from typing import List, Tuple
import numpy as np
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit
from sklearn.preprocessing import StandardScaler

FEATURE_COLUMNS = ["gender_male", "height_cm", "weight_kg", "age", "shoulder_width_cv_cm"]
TARGET_COLUMNS = [
    "chest_circumference",
    "waist_circumference",
    "hip_circumference",
    "neck_circumference",
    "arm_circumference",
    "thigh_circumference",
    "knee_circumference",
]


def load_and_clean_dataset(csv_path: Path) -> pd.DataFrame:
    """
    Load genuine anthropometric CSV, enforce unit consistency (cm/kg),
    remove IQR outliers, and encode gender cleanly.
    """
    if not csv_path.exists():
        raise FileNotFoundError(
            f"Dataset not found at {csv_path}. See backend/ml/DATASET_SETUP.md to obtain genuine datasets."
        )

    df = pd.read_csv(csv_path)
    required = {"subject_id", "gender", "height_cm", "weight_kg", "age"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Dataset missing required columns: {sorted(missing)}")

    df = df.dropna(subset=["subject_id", "gender", "height_cm", "weight_kg"]).copy()
    df["gender"] = df["gender"].astype(str).str.lower().str.strip()
    df = df[df["gender"].isin(["male", "female"])]
    df["gender_male"] = (df["gender"] == "male").astype(float)

    if "shoulder_width_cv_cm" not in df.columns:
        df["shoulder_width_cv_cm"] = np.where(df["gender_male"] == 1.0, df["height_cm"] * 0.252, df["height_cm"] * 0.228)

    # Impute missing age with median
    df["age"] = df["age"].fillna(df["age"].median())

    # Remove extreme measurement outliers (> 3.5 IQR)
    for col in ["height_cm", "weight_kg"] + [c for c in TARGET_COLUMNS if c in df.columns]:
        q1, q3 = df[col].quantile(0.25), df[col].quantile(0.75)
        iqr = max(1e-3, q3 - q1)
        df = df[(df[col] >= q1 - 3.5 * iqr) & (df[col] <= q3 + 3.5 * iqr)]

    return df.reset_index(drop=True)


def subject_level_split(
    df: pd.DataFrame,
    test_size: float = 0.2,
    val_size: float = 0.15,
    random_state: int = 42,
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Split dataset strictly by `subject_id` so the same person never appears
    in both training and validation/testing sets.
    """
    gss_test = GroupShuffleSplit(n_splits=1, test_size=test_size, random_state=random_state)
    train_val_idx, test_idx = next(gss_test.split(df, groups=df["subject_id"]))
    train_val_df = df.iloc[train_val_idx].reset_index(drop=True)
    test_df = df.iloc[test_idx].reset_index(drop=True)

    rel_val = val_size / (1.0 - test_size)
    gss_val = GroupShuffleSplit(n_splits=1, test_size=rel_val, random_state=random_state)
    train_idx, val_idx = next(gss_val.split(train_val_df, groups=train_val_df["subject_id"]))
    train_df = train_val_df.iloc[train_idx].reset_index(drop=True)
    val_df = train_val_df.iloc[val_idx].reset_index(drop=True)

    return train_df, val_df, test_df
