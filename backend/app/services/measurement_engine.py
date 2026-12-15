import math
from typing import Any, Dict, List, Optional, Tuple
import joblib
import numpy as np
from app.core.config import settings
from app.services.body_segmentation import measure_horizontal_span_at_y, segment_body_silhouette

MEASUREMENT_META: List[Dict[str, str]] = [
    {"key": "chest_circumference", "name": "Chest Circumference", "category": "upper_body", "color_hex": "#3B82F6"},
    {"key": "shoulder_width", "name": "Shoulder Width", "category": "upper_body", "color_hex": "#F97316"},
    {"key": "neck_circumference", "name": "Neck Circumference", "category": "upper_body", "color_hex": "#06B6D4"},
    {"key": "sleeve_length", "name": "Sleeve Length", "category": "upper_body", "color_hex": "#EF4444"},
    {"key": "arm_circumference", "name": "Arm Circumference", "category": "upper_body", "color_hex": "#EC4899"},
    {"key": "shirt_length", "name": "Shirt Length", "category": "upper_body", "color_hex": "#6366F1"},
    {"key": "waist_circumference", "name": "Waist Circumference", "category": "lower_body", "color_hex": "#10B981"},
    {"key": "hip_circumference", "name": "Hip Circumference", "category": "lower_body", "color_hex": "#8B5CF6"},
    {"key": "thigh_circumference", "name": "Thigh Circumference", "category": "lower_body", "color_hex": "#14B8A6"},
    {"key": "knee_circumference", "name": "Knee Circumference", "category": "lower_body", "color_hex": "#F59E0B"},
    {"key": "inseam", "name": "Inseam", "category": "lower_body", "color_hex": "#EAB308"},
    {"key": "outseam", "name": "Outseam", "category": "lower_body", "color_hex": "#A855F7"},
]


def _ramanujan_ellipse_circumference(width_cm: float, depth_cm: float) -> float:
    a = max(1.0, width_cm / 2.0)
    b = max(1.0, depth_cm / 2.0)
    h = ((a - b) ** 2) / ((a + b) ** 2)
    return math.pi * (a + b) * (1.0 + (3.0 * h) / (10.0 + math.sqrt(4.0 - 3.0 * h)))


def _dist_px(p1: Dict[str, float], p2: Dict[str, float]) -> float:
    return math.hypot(p1["px"] - p2["px"], p1["py"] - p2["py"])


def _compute_px_to_cm(landmarks: Dict[str, Dict[str, float]], height_cm: float) -> Optional[float]:
    if not landmarks or "nose" not in landmarks:
        return None
    nose_y = landmarks["nose"]["py"]
    ankle_ys = [landmarks[k]["py"] for k in ("left_ankle", "right_ankle", "left_heel", "right_heel") if k in landmarks]
    if not ankle_ys:
        return None
    foot_y = max(ankle_ys)
    nose_to_ankle_px = max(10.0, foot_y - nose_y)
    total_body_px = nose_to_ankle_px / 0.89
    return height_cm / total_body_px


def _anthropometric_baseline(gender: str, height_cm: float, weight_kg: float) -> Dict[str, float]:
    bmi = weight_kg / ((height_cm / 100.0) ** 2)
    bmi_factor = max(0.82, min(1.35, 1.0 + (bmi - 22.0) * 0.018))

    if gender == "male":
        return {
            "chest_circumference": round(height_cm * 0.555 * bmi_factor, 1),
            "shoulder_width": round(height_cm * 0.252 * (0.95 + 0.05 * bmi_factor), 1),
            "neck_circumference": round(height_cm * 0.215 * (0.9 + 0.1 * bmi_factor), 1),
            "sleeve_length": round(height_cm * 0.352, 1),
            "arm_circumference": round(height_cm * 0.175 * bmi_factor, 1),
            "shirt_length": round(height_cm * 0.415, 1),
            "waist_circumference": round(height_cm * 0.468 * (bmi_factor ** 1.15), 1),
            "hip_circumference": round(height_cm * 0.542 * bmi_factor, 1),
            "thigh_circumference": round(height_cm * 0.312 * bmi_factor, 1),
            "knee_circumference": round(height_cm * 0.215 * (0.95 + 0.05 * bmi_factor), 1),
            "inseam": round(height_cm * 0.452, 1),
            "outseam": round(height_cm * 0.585, 1),
        }
    return {
        "chest_circumference": round(height_cm * 0.532 * bmi_factor, 1),
        "shoulder_width": round(height_cm * 0.228 * (0.95 + 0.05 * bmi_factor), 1),
        "neck_circumference": round(height_cm * 0.195 * (0.9 + 0.1 * bmi_factor), 1),
        "sleeve_length": round(height_cm * 0.336, 1),
        "arm_circumference": round(height_cm * 0.162 * bmi_factor, 1),
        "shirt_length": round(height_cm * 0.388, 1),
        "waist_circumference": round(height_cm * 0.432 * (bmi_factor ** 1.15), 1),
        "hip_circumference": round(height_cm * 0.562 * bmi_factor, 1),
        "thigh_circumference": round(height_cm * 0.320 * bmi_factor, 1),
        "knee_circumference": round(height_cm * 0.208 * (0.95 + 0.05 * bmi_factor), 1),
        "inseam": round(height_cm * 0.456, 1),
        "outseam": round(height_cm * 0.592, 1),
    }


def estimate_measurements(
    gender: str,
    height_cm: float,
    weight_kg: float,
    age: int,
    front_bgr: Any,
    side_bgr: Any,
    front_landmarks: Dict[str, Dict[str, float]],
    side_landmarks: Dict[str, Dict[str, float]],
) -> Tuple[List[Dict[str, Any]], str, List[str]]:
    """
    Hybrid CV + ML Pipeline:
    - Direct Geometric (CV): linear/planar dimensions directly visible in 2D Pose + Silhouette
      (shoulder_width, sleeve_length, shirt_length, outseam, neck_circumference, knee_circumference).
    - ML-Predicted (Amazon BodyM XGBoost): 3D circumferences & occluded dimensions
      (chest, waist, hip, arm, thigh, inseam), blended with CV silhouette when photos are present.
    """
    warnings: List[str] = [
        "Measurements combine Computer Vision geometry and our Amazon BodyM ML regression model. "
        "Review dimensions in the 3D viewer before finalizing."
    ]

    baseline = _anthropometric_baseline(gender, height_cm, weight_kg)
    front_scale = _compute_px_to_cm(front_landmarks, height_cm)
    side_scale = _compute_px_to_cm(side_landmarks, height_cm)

    has_ml_model = settings.TRAINED_MODEL_PATH.exists()
    ml_bundle = joblib.load(settings.TRAINED_MODEL_PATH) if has_ml_model else None

    ml_preds: Dict[str, float] = {}
    if ml_bundle is not None:
        try:
            model = ml_bundle["model"]
            target_cols = ml_bundle["targets"]
            bmi = weight_kg / ((height_cm / 100.0) ** 2)
            row = np.array([[1.0 if gender == "male" else 0.0, height_cm, weight_kg, bmi]])
            preds = model.predict(row)[0]
            for idx, t_key in enumerate(target_cols):
                ml_preds[t_key] = round(float(preds[idx]), 1)
        except Exception:
            ml_preds = {}

    values: Dict[str, float] = {}
    methods: Dict[str, str] = {}
    statuses: Dict[str, str] = {}
    notes: Dict[str, str] = {}

    if front_scale is not None and front_bgr is not None:
        analysis_mode = "cv_plus_ml" if ml_preds else "cv_geometric"
        front_mask = segment_body_silhouette(front_bgr, front_landmarks)
        side_mask = segment_body_silhouette(side_bgr, side_landmarks) if (side_scale and side_bgr is not None) else None

        ls = front_landmarks["left_shoulder"]
        rs = front_landmarks["right_shoulder"]
        lh = front_landmarks["left_hip"]
        rh = front_landmarks["right_hip"]

        shoulder_mid_y = (ls["py"] + rs["py"]) / 2.0
        hip_mid_y = (lh["py"] + rh["py"]) / 2.0
        ankle_mid_y = (front_landmarks["left_ankle"]["py"] + front_landmarks["right_ankle"]["py"]) / 2.0

        # Direct Geometric linear dimensions
        shoulder_cm = _dist_px(ls, rs) * front_scale * 1.12
        values["shoulder_width"] = round(max(30.0, min(65.0, shoulder_cm)), 1)
        methods["shoulder_width"] = "direct_geometric"
        statuses["shoulder_width"] = "estimated"
        notes["shoulder_width"] = "Measured directly from left-to-right shoulder landmarks calibrated by height."

        if all(k in front_landmarks for k in ("left_elbow", "left_wrist", "right_elbow", "right_wrist")):
            left_arm = (_dist_px(ls, front_landmarks["left_elbow"]) + _dist_px(front_landmarks["left_elbow"], front_landmarks["left_wrist"])) * front_scale
            right_arm = (_dist_px(rs, front_landmarks["right_elbow"]) + _dist_px(front_landmarks["right_elbow"], front_landmarks["right_wrist"])) * front_scale
            values["sleeve_length"] = round(max(45.0, min(85.0, (left_arm + right_arm) / 2.0)), 1)
            methods["sleeve_length"] = "direct_geometric"
            statuses["sleeve_length"] = "estimated"
            notes["sleeve_length"] = "Measured directly along shoulder-elbow-wrist landmarks."

        outseam_cm = max(75.0, min(125.0, (ankle_mid_y - hip_mid_y) * front_scale * 1.04))
        values["outseam"] = round(outseam_cm, 1)
        methods["outseam"] = "direct_geometric"
        statuses["outseam"] = "estimated"
        notes["outseam"] = "Measured directly from hip-to-ankle landmark span."

        values["shirt_length"] = round(max(52.0, min(92.0, (hip_mid_y - shoulder_mid_y) * front_scale * 1.22)), 1)
        methods["shirt_length"] = "direct_geometric"
        statuses["shirt_length"] = "estimated"
        notes["shirt_length"] = "Measured directly from shoulder-to-hip torso span."

        # Torso & Neck CV widths/depths
        x_left_torso = int(min(ls["px"], rs["px"], lh["px"], rh["px"]) - 12)
        x_right_torso = int(max(ls["px"], rs["px"], lh["px"], rh["px"]) + 12)
        chest_y = int(shoulder_mid_y + (hip_mid_y - shoulder_mid_y) * 0.28)
        waist_y = int(shoulder_mid_y + (hip_mid_y - shoulder_mid_y) * 0.70)
        hip_y = int(hip_mid_y + (ankle_mid_y - hip_mid_y) * 0.08)
        neck_y = int(front_landmarks["nose"]["py"] + (shoulder_mid_y - front_landmarks["nose"]["py"]) * 0.68)

        neck_cx = int((ls["px"] + rs["px"]) * 0.5)
        neck_half_px = max(12, int(9.0 / max(front_scale, 0.05)))
        chest_w_cm = measure_horizontal_span_at_y(front_mask, chest_y, x_left_torso, x_right_torso) * front_scale
        waist_w_cm = measure_horizontal_span_at_y(front_mask, waist_y, x_left_torso, x_right_torso) * front_scale
        hip_w_cm = measure_horizontal_span_at_y(front_mask, hip_y, x_left_torso, x_right_torso) * front_scale
        neck_w_cm = measure_horizontal_span_at_y(
            front_mask, neck_y, max(0, neck_cx - neck_half_px), neck_cx + neck_half_px
        ) * front_scale

        if side_mask is not None and side_scale is not None and "left_shoulder" in side_landmarks and "left_hip" in side_landmarks:
            s_sh_y = (side_landmarks["left_shoulder"]["py"] + side_landmarks["right_shoulder"]["py"]) / 2.0
            s_hp_y = (side_landmarks["left_hip"]["py"] + side_landmarks["right_hip"]["py"]) / 2.0
            s_an_y = (side_landmarks["left_ankle"]["py"] + side_landmarks["right_ankle"]["py"]) / 2.0
            chest_d_cm = measure_horizontal_span_at_y(side_mask, int(s_sh_y + (s_hp_y - s_sh_y) * 0.28)) * side_scale
            waist_d_cm = measure_horizontal_span_at_y(side_mask, int(s_sh_y + (s_hp_y - s_sh_y) * 0.70)) * side_scale
            hip_d_cm = measure_horizontal_span_at_y(side_mask, int(s_hp_y + (s_an_y - s_hp_y) * 0.08)) * side_scale
            neck_d_cm = neck_w_cm * 0.92
        else:
            chest_d_cm, waist_d_cm, hip_d_cm, neck_d_cm = chest_w_cm * 0.68, waist_w_cm * 0.70, hip_w_cm * 0.65, neck_w_cm * 0.92

        if 8.5 < neck_w_cm < 16.5:
            cv_neck = _ramanujan_ellipse_circumference(neck_w_cm, neck_d_cm)
            blended_neck = 0.60 * cv_neck + 0.40 * values["neck_circumference"]
            values["neck_circumference"] = round(max(28.0, min(48.0, blended_neck)), 1)
            methods["neck_circumference"] = "direct_geometric"
            statuses["neck_circumference"] = "estimated"
            notes["neck_circumference"] = "Measured from CV neck silhouette span."

        # Blend CV ellipse with ML prediction for 3D circumferences (Chest, Waist, Hip)
        for m_key, w_cm, d_cm, lo, hi in [
            ("chest_circumference", chest_w_cm, chest_d_cm, 65.0, 155.0),
            ("waist_circumference", waist_w_cm, waist_d_cm, 55.0, 150.0),
            ("hip_circumference", hip_w_cm, hip_d_cm, 70.0, 160.0),
        ]:
            if w_cm > 15.0 and d_cm > 10.0:
                cv_circ = max(lo, min(hi, _ramanujan_ellipse_circumference(w_cm, d_cm)))
                if m_key in ml_preds:
                    values[m_key] = round(0.65 * cv_circ + 0.35 * ml_preds[m_key], 1)
                    methods[m_key] = "cv_plus_ml"
                    statuses[m_key] = "estimated"
                    notes[m_key] = "Fused CV front/side silhouette ellipse with Amazon BodyM ML model."
                else:
                    values[m_key] = round(cv_circ, 1)
                    methods[m_key] = "direct_geometric"
                    statuses[m_key] = "estimated"
                    notes[m_key] = "Ellipse circumference from CV front width and side depth."

        # Knee circumference from CV (bounded around knee landmark in cm)
        if "left_knee" in front_landmarks:
            lk = front_landmarks["left_knee"]
            knee_half_px = max(12, int(8.5 / max(front_scale, 0.05)))
            knee_w_cm = measure_horizontal_span_at_y(
                front_mask, int(lk["py"]), max(0, int(lk["px"]) - knee_half_px), int(lk["px"]) + knee_half_px
            ) * front_scale
            if 7.5 < knee_w_cm < 15.8:
                cv_knee = _ramanujan_ellipse_circumference(knee_w_cm, knee_w_cm * 0.92)
                blended_knee = 0.60 * cv_knee + 0.40 * values["knee_circumference"]
                values["knee_circumference"] = round(max(28.0, min(48.0, blended_knee)), 1)
                methods["knee_circumference"] = "direct_geometric"
                statuses["knee_circumference"] = "estimated"
                notes["knee_circumference"] = "Extracted from knee-level leg silhouette span."
    else:
        analysis_mode = "ml_bodym_model" if ml_preds else "anthropometric_fallback"

    # Use Amazon BodyM ML predictions for occluded/3D targets (inseam, arm, thigh) & any missing fields
    for k, pred_val in ml_preds.items():
        if k not in values:
            values[k] = pred_val
            methods[k] = "ml_predicted"
            statuses[k] = "estimated"
            notes[k] = "Predicted by XGBoost regression model trained on Amazon BodyM."

    results: List[Dict[str, Any]] = []
    for meta in MEASUREMENT_META:
        k = meta["key"]
        if k not in values:
            values[k] = baseline[k]
            methods[k] = "anthropometric_estimate"
            statuses[k] = "uncertain"
            notes[k] = "Estimated from height/weight proportions."

        results.append({
            "key": k,
            "name": meta["name"],
            "category": meta["category"],
            "estimated_cm": values[k],
            "method": methods[k],
            "confidence_status": statuses[k],
            "confidence_note": notes[k],
            "color_hex": meta["color_hex"],
        })

    return results, analysis_mode, warnings
