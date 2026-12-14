from typing import Dict, List

GARMENT_CATALOG: Dict[str, List[Dict[str, object]]] = {
    "male": [
        {
            "garment_type": "formal_shirt",
            "label": "Formal Shirt",
            "category": "upper",
            "designs": ["Classic Point Collar", "Spread Collar", "Mandarin Collar", "French Cuff", "Slim Tuxedo Pleat"],
            "sleeves": ["full", "half"],
            "base_price_hint": "Tailored Business",
        },
        {
            "garment_type": "casual_shirt",
            "label": "Casual Shirt",
            "category": "upper",
            "designs": ["Button-Down Oxford", "Camp Collar", "Cuban Collar", "Denim Overshirt", "Flannel Check"],
            "sleeves": ["full", "half", "roll_up"],
            "base_price_hint": "Everyday Smart",
        },
        {
            "garment_type": "t_shirt",
            "label": "T-Shirt / Polo",
            "category": "upper",
            "designs": ["Crew Neck", "V-Neck", "Polo Collar", "Henley", "Raglan Sport"],
            "sleeves": ["half", "full", "sleeveless"],
            "base_price_hint": "Essential Knit",
        },
        {
            "garment_type": "blazer_jacket",
            "label": "Blazer / Suit Jacket",
            "category": "upper",
            "designs": ["Two-Button Notch Lapel", "Double-Breasted Peak", "Nehru Bandhgala", "Casual Unstructured"],
            "sleeves": ["full"],
            "base_price_hint": "Structured Tailoring",
        },
        {
            "garment_type": "formal_trousers",
            "label": "Formal Trousers / Pants",
            "category": "lower",
            "designs": ["Flat Front", "Single Pleat", "Double Pleat", "Gurkha Waist"],
            "sleeves": ["none"],
            "base_price_hint": "Tailored Suiting",
        },
        {
            "garment_type": "casual_trousers",
            "label": "Jeans / Chinos / Casual Pants",
            "category": "lower",
            "designs": ["Chino Cut", "Slim Tapered Jeans", "Straight Denim", "Cargo Tailored", "Drawstring Relaxed"],
            "sleeves": ["none"],
            "base_price_hint": "Weekend & Denim",
        },
        {
            "garment_type": "shorts",
            "label": "Shorts",
            "category": "lower",
            "designs": ["Chino Shorts", "Cargo Shorts", "Athletic Drawstring"],
            "sleeves": ["none"],
            "base_price_hint": "Summer Casual",
        },
        {
            "garment_type": "traditional_kurta",
            "label": "Traditional (Kurta / Sherwani)",
            "category": "full",
            "designs": ["Straight Kurta", "Pathani Cut", "Sherwani Long Coat", "Kurta Pajama Set"],
            "sleeves": ["full", "three_quarter"],
            "base_price_hint": "Heritage Occasion",
        },
    ],
    "female": [
        {
            "garment_type": "blouse",
            "label": "Blouse",
            "category": "upper",
            "designs": ["Princess Cut", "Boat Neck", "Sweetheart Neck", "High Neck", "Backless Tie"],
            "sleeves": ["short", "elbow", "full", "sleeveless"],
            "base_price_hint": "Precision Tailored",
        },
        {
            "garment_type": "shirt",
            "label": "Women's Shirt",
            "category": "upper",
            "designs": ["Classic Tailored", "Mandarin Collar", "Wrap Front", "Oversized Boyfriend", "Ruffle Collar"],
            "sleeves": ["full", "three_quarter", "half"],
            "base_price_hint": "Workwear & Smart",
        },
        {
            "garment_type": "tops_tshirt",
            "label": "Tops / T-Shirt",
            "category": "upper",
            "designs": ["Crew Neck Tee", "V-Neck", "Peplum Top", "Crop Top", "Puff Sleeve Top"],
            "sleeves": ["half", "short", "full", "sleeveless"],
            "base_price_hint": "Casual & Chic",
        },
        {
            "garment_type": "blazer_women",
            "label": "Blazer / Coat",
            "category": "upper",
            "designs": ["Single-Breasted Tailored", "Longline Trench", "Cropped Jacket"],
            "sleeves": ["full", "three_quarter"],
            "base_price_hint": "Structured Layer",
        },
        {
            "garment_type": "kurti",
            "label": "Kurti / Tunic",
            "category": "upper_long",
            "designs": ["A-Line", "Straight Cut", "Anarkali Flared", "Angrakha", "High-Low Hem"],
            "sleeves": ["three_quarter", "full", "short", "sleeveless"],
            "base_price_hint": "Ethnic Contemporary",
        },
        {
            "garment_type": "dress",
            "label": "Dress / Gown",
            "category": "full",
            "designs": ["Shift Dress", "Wrap Dress", "Fit & Flare", "Maxi Gown", "A-Line Midi"],
            "sleeves": ["short", "sleeveless", "three_quarter", "full"],
            "base_price_hint": "Occasion & Daywear",
        },
        {
            "garment_type": "trousers",
            "label": "Trousers / Palazzo / Jeans",
            "category": "lower",
            "designs": ["High-Waist Straight", "Wide Leg Palazzo", "Cigarette Pant", "Mom Jeans", "Flared Jeans"],
            "sleeves": ["none"],
            "base_price_hint": "Structured Drape",
        },
        {
            "garment_type": "skirt",
            "label": "Skirt",
            "category": "lower",
            "designs": ["A-Line Midi", "Pencil Cut", "Pleated", "Wrap Maxi Skirt"],
            "sleeves": ["none"],
            "base_price_hint": "Custom Waist Fit",
        },
        {
            "garment_type": "traditional_saree_set",
            "label": "Traditional (Lehenga / Anarkali / Suit)",
            "category": "full",
            "designs": ["Flared Anarkali", "Paneled Lehenga", "Salwar Suit", "Sharara Set"],
            "sleeves": ["three_quarter", "short", "full", "sleeveless"],
            "base_price_hint": "Festive Bespoke",
        },
    ],
}


def recommend_size(
    gender: str,
    garment_type: str,
    measurements: Dict[str, float],
    fit_preference: str = "regular",
) -> str:
    lower_types = {"formal_trousers", "casual_trousers", "shorts", "trousers", "skirt"}
    if garment_type in lower_types:
        ref = max(measurements.get("waist_circumference", 80.0), measurements.get("hip_circumference", 94.0) - 14.0)
        thresholds = (
            [(72, "XS"), (78, "S"), (84, "M"), (92, "L"), (100, "XL"), (108, "2XL")]
            if gender == "male"
            else [(66, "XS"), (72, "S"), (78, "M"), (86, "L"), (94, "XL"), (104, "2XL")]
        )
    else:
        ref = measurements.get("chest_circumference", 96.0)
        thresholds = (
            [(88, "XS"), (94, "S"), (100, "M"), (108, "L"), (116, "XL"), (124, "2XL")]
            if gender == "male"
            else [(82, "XS"), (88, "S"), (94, "M"), (102, "L"), (110, "XL"), (120, "2XL")]
        )

    base_size = "3XL"
    for limit, label in thresholds:
        if ref <= limit:
            base_size = label
            break
    return base_size
