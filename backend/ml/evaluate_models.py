from typing import Dict, List
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, root_mean_squared_error


def evaluate_predictions(
    meta_df: pd.DataFrame,
    y_true: np.ndarray,
    y_pred: np.ndarray,
    target_names: List[str],
) -> Dict[str, Dict[str, float]]:
    """
    Report MAE and RMSE in centimetres per measurement, plus breakdown by gender
    and BMI body-size group on unseen test subjects.
    """
    report: Dict[str, Dict[str, float]] = {}
    for idx, name in enumerate(target_names):
        mae = float(mean_absolute_error(y_true[:, idx], y_pred[:, idx]))
        rmse = float(root_mean_squared_error(y_true[:, idx], y_pred[:, idx]))
        report[name] = {"mae_cm": round(mae, 2), "rmse_cm": round(rmse, 2)}
        print(f"  {name:<24} | MAE: {mae:.2f} cm | RMSE: {rmse:.2f} cm")

    # Gender breakdown
    for gender in ("male", "female"):
        mask = (meta_df["gender"] == gender).to_numpy()
        if mask.sum() > 0:
            g_mae = float(mean_absolute_error(y_true[mask], y_pred[mask]))
            print(f"  [Gender={gender:<6}] Overall MAE: {g_mae:.2f} cm (n={mask.sum()})")

    # Body-size breakdown via BMI
    bmi = meta_df["weight_kg"] / ((meta_df["height_cm"] / 100.0) ** 2)
    for label, cond in [("BMI<20", bmi < 20), ("20<=BMI<27", (bmi >= 20) & (bmi < 27)), ("BMI>=27", bmi >= 27)]:
        m = cond.to_numpy()
        if m.sum() > 0:
            b_mae = float(mean_absolute_error(y_true[m], y_pred[m]))
            print(f"  [{label:<10}] Overall MAE: {b_mae:.2f} cm (n={m.sum()})")

    return report
