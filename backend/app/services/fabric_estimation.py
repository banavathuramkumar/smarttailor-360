import math
from typing import Any, Dict, List, Tuple
from app.services.clothing_recommendation import GARMENT_CATALOG, recommend_size

FIT_EASE_CM = {
    "slim": 4.0,
    "regular": 8.0,
    "relaxed": 12.0,
    "loose": 16.0,
}

LENGTH_MULTIPLIER = {
    "short": 0.88,
    "standard": 1.0,
    "long": 1.12,
}

SLEEVE_RATIO = {
    "none": 0.0,
    "sleeveless": 0.0,
    "short": 0.36,
    "half": 0.42,
    "elbow": 0.52,
    "three_quarter": 0.72,
    "full": 1.0,
    "roll_up": 1.0,
}


def _pack_panels_into_fabric_width(
    panels: List[Tuple[str, float, float]],
    usable_width_cm: float,
) -> Tuple[float, List[Dict[str, Any]], float]:
    rows_summary: List[Dict[str, Any]] = []
    current_row_width = 0.0
    current_row_height = 0.0
    current_row_panels: List[str] = []
    total_length_cm = 0.0
    total_panel_area = 0.0

    for name, pw, pl in panels:
        total_panel_area += pw * pl
        eff_w = min(pw, usable_width_cm)
        if current_row_width + eff_w <= usable_width_cm and current_row_panels:
            current_row_width += eff_w
            current_row_height = max(current_row_height, pl)
            current_row_panels.append(name)
        else:
            if current_row_panels:
                total_length_cm += current_row_height
                rows_summary.append({
                    "panels": current_row_panels,
                    "row_width_cm": round(current_row_width, 1),
                    "row_length_cm": round(current_row_height, 1),
                })
            current_row_width = eff_w
            current_row_height = pl
            current_row_panels = [name]

    if current_row_panels:
        total_length_cm += current_row_height
        rows_summary.append({
            "panels": current_row_panels,
            "row_width_cm": round(current_row_width, 1),
            "row_length_cm": round(current_row_height, 1),
        })

    total_fabric_area = max(1.0, total_length_cm * usable_width_cm)
    wastage_pct = max(0.0, min(65.0, (1.0 - (total_panel_area / total_fabric_area)) * 100.0))
    return total_length_cm, rows_summary, round(wastage_pct, 1)


def _get_garment_label(gender: str, garment_type: str) -> str:
    for item in GARMENT_CATALOG.get(gender, []):
        if item["garment_type"] == garment_type:
            return str(item["label"])
    return garment_type.replace("_", " ").title()


def estimate_garment_fabric(
    gender: str,
    measurements: Dict[str, float],
    garment_type: str,
    design: str,
    sleeve_type: str,
    fit_preference: str,
    length_preference: str,
    fabric_width_inches: float = 44.0,
    seam_allowance_cm: float = 1.5,
    cutting_allowance_pct: float = 10.0,
) -> Dict[str, Any]:
    usable_width_cm = (fabric_width_inches * 2.54) - 2.0
    ease_cm = FIT_EASE_CM.get(fit_preference, 8.0)
    len_mult = LENGTH_MULTIPLIER.get(length_preference, 1.0)
    seam_2 = seam_allowance_cm * 2.0

    chest = measurements.get("chest_circumference", 96.0)
    waist = measurements.get("waist_circumference", 82.0)
    hip = measurements.get("hip_circumference", 96.0)
    sleeve_len = measurements.get("sleeve_length", 61.0)
    arm_circ = measurements.get("arm_circumference", 31.0)
    shirt_len = measurements.get("shirt_length", 72.0)
    outseam = measurements.get("outseam", 102.0)
    thigh = measurements.get("thigh_circumference", 55.0)

    panels: List[Tuple[str, float, float]] = []
    pattern_template = "exact_panel_layout"
    hem_allowance = 3.5

    if garment_type in {"formal_shirt", "casual_shirt", "shirt", "t_shirt", "tops_tshirt"}:
        body_w = ((max(chest, waist) + ease_cm) / 2.0) + seam_2
        body_l = (shirt_len * len_mult) + seam_2 + hem_allowance
        panels.append(("Front Bodice", body_w, body_l))
        panels.append(("Back Bodice", body_w, body_l))

        s_ratio = SLEEVE_RATIO.get(sleeve_type, 1.0)
        if s_ratio > 0:
            s_w = arm_circ + ease_cm * 0.65 + seam_2 + 4.0
            s_l = (sleeve_len * s_ratio) + seam_2 + 4.0
            panels.append(("Left Sleeve", s_w, s_l))
            panels.append(("Right Sleeve", s_w, s_l))

        if garment_type in {"formal_shirt", "casual_shirt", "shirt"}:
            panels.append(("Collar & Stand", 46.0, 12.0))
            panels.append(("Cuffs & Placket", 28.0, 16.0))

    elif garment_type in {"blazer_jacket", "blazer_women"}:
        body_w = ((max(chest, waist) + ease_cm + 4.0) / 2.0) + seam_2
        body_l = ((shirt_len + 6.0) * len_mult) + seam_2 + 4.0
        panels.append(("Front Left Panel", body_w * 0.52, body_l))
        panels.append(("Front Right Panel", body_w * 0.52, body_l))
        panels.append(("Back Panel", body_w, body_l))
        s_w = arm_circ + ease_cm * 0.75 + seam_2 + 5.0
        s_l = sleeve_len + seam_2 + 4.0
        panels.append(("Left Two-Piece Sleeve", s_w, s_l))
        panels.append(("Right Two-Piece Sleeve", s_w, s_l))
        panels.append(("Lapel & Facing", 36.0, 48.0))

    elif garment_type == "blouse":
        body_w = ((max(chest, waist) + ease_cm * 0.6) / 2.0) + seam_2 + 2.0
        body_l = (40.0 * len_mult) + seam_2 + 3.0
        panels.append(("Front Blouse Panel", body_w, body_l))
        panels.append(("Back Blouse Panel", body_w, body_l))
        s_ratio = SLEEVE_RATIO.get(sleeve_type, 0.36)
        if s_ratio > 0:
            s_w = arm_circ + 4.0 + seam_2
            s_l = (sleeve_len * s_ratio) + seam_2 + 3.0
            panels.append(("Left Sleeve", s_w, s_l))
            panels.append(("Right Sleeve", s_w, s_l))

    elif garment_type in {"kurti", "traditional_kurta"}:
        flare = 1.18 if "anarkali" in design.lower() else 1.05
        body_w = ((max(chest, hip) + ease_cm) / 2.0) * flare + seam_2
        base_len = 102.0 if garment_type == "kurti" else 106.0
        body_l = (base_len * len_mult) + seam_2 + 4.0
        panels.append(("Front Panel", body_w, body_l))
        panels.append(("Back Panel", body_w, body_l))
        s_ratio = SLEEVE_RATIO.get(sleeve_type, 0.72)
        if s_ratio > 0:
            s_w = arm_circ + 5.0 + seam_2
            s_l = (sleeve_len * s_ratio) + seam_2 + 3.0
            panels.append(("Left Sleeve", s_w, s_l))
            panels.append(("Right Sleeve", s_w, s_l))

    elif garment_type in {"formal_trousers", "casual_trousers", "trousers", "shorts"}:
        leg_w = max(hip / 2.0 + ease_cm * 0.5, thigh + ease_cm * 0.6) + seam_2
        if "wide" in design.lower() or "palazzo" in design.lower():
            leg_w *= 1.25
        base_leg = (outseam * 0.46) if garment_type == "shorts" else outseam
        leg_l = (base_leg * len_mult) + seam_2 + 5.0
        panels.append(("Left Front Leg", leg_w * 0.48, leg_l))
        panels.append(("Left Back Leg", leg_w * 0.54, leg_l))
        panels.append(("Right Front Leg", leg_w * 0.48, leg_l))
        panels.append(("Right Back Leg", leg_w * 0.54, leg_l))
        panels.append(("Waistband & Pockets", waist + 12.0, 14.0))

    elif garment_type == "skirt":
        flare = 1.45 if "a-line" in design.lower() or "pleated" in design.lower() else 1.05
        skirt_w = ((hip + ease_cm) / 2.0) * flare + seam_2
        skirt_l = (68.0 * len_mult) + seam_2 + 4.0
        panels.append(("Front Skirt Panel", skirt_w, skirt_l))
        panels.append(("Back Skirt Panel", skirt_w, skirt_l))
        panels.append(("Waistband", waist + 8.0, 10.0))

    else:
        pattern_template = "approximate_multi_panel_estimate"
        flare = 1.45 if ("flare" in design.lower() or "anarkali" in design.lower() or "lehenga" in design.lower()) else 1.15
        bodice_w = ((max(chest, hip) + ease_cm) / 2.0) * flare + seam_2
        dress_l = (118.0 * len_mult) + seam_2 + 5.0
        panels.append(("Front Full Panel", bodice_w, dress_l))
        panels.append(("Back Full Panel", bodice_w, dress_l))
        s_ratio = SLEEVE_RATIO.get(sleeve_type, 0.36)
        if s_ratio > 0:
            s_w = arm_circ + 5.0 + seam_2
            s_l = (sleeve_len * s_ratio) + seam_2 + 3.0
            panels.append(("Left Sleeve", s_w, s_l))
            panels.append(("Right Sleeve", s_w, s_l))

    base_length_cm, layout_rows, wastage_pct = _pack_panels_into_fabric_width(panels, usable_width_cm)
    extra_cm = base_length_cm * (cutting_allowance_pct / 100.0)
    total_cm = base_length_cm + extra_cm

    estimated_meters = round(math.ceil((total_cm / 100.0) * 20.0) / 20.0, 2)
    extra_meters = round(extra_cm / 100.0, 2)
    rec_size = recommend_size(gender, garment_type, measurements, fit_preference)

    return {
        "garment_type": garment_type,
        "garment_label": _get_garment_label(gender, garment_type),
        "design": design,
        "sleeve_type": sleeve_type,
        "fit_preference": fit_preference,
        "length_preference": length_preference,
        "fabric_width_inches": fabric_width_inches,
        "seam_allowance_cm": seam_allowance_cm,
        "cutting_allowance_pct": cutting_allowance_pct,
        "recommended_size": rec_size,
        "estimated_fabric_meters": estimated_meters,
        "extra_allowance_meters": extra_meters,
        "cutting_wastage_pct": wastage_pct,
        "calculation_breakdown": {
            "template_precision": pattern_template,
            "usable_fabric_width_cm": round(usable_width_cm, 1),
            "fit_ease_cm": ease_cm,
            "base_layout_length_cm": round(base_length_cm, 1),
            "cutting_allowance_cm": round(extra_cm, 1),
            "panels": [
                {"name": p[0], "width_cm": round(p[1], 1), "length_cm": round(p[2], 1)}
                for p in panels
            ],
            "layout_rows": layout_rows,
            "note": (
                "Preliminary geometric pattern estimate. Directional prints, plaids, or matching linings may require +0.25m to +0.50m."
            ),
        },
    }
