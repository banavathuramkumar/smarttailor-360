import io
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas
from reportlab.platypus import Table, TableStyle

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"

NAVY = colors.HexColor("#060B19")
CARD_DARK = colors.HexColor("#081226")
SLATE = colors.HexColor("#1E293B")
ELECTRIC_BLUE = colors.HexColor("#3B82F6")
CYAN_WIRE = colors.HexColor("#22D3EE")
CYAN_FILL = colors.HexColor("#0E4A6B")
LIGHT_BG = colors.HexColor("#F8FAFC")
BORDER = colors.HexColor("#CBD5E1")
MUTED = colors.HexColor("#64748B")
WHITE = colors.white

COLOR_MAP = {
    "chest_circumference": colors.HexColor("#38BDF8"),
    "waist_circumference": colors.HexColor("#22D3EE"),
    "hip_circumference": colors.HexColor("#A78BFA"),
    "shoulder_width": colors.HexColor("#FB923C"),
    "neck_circumference": colors.HexColor("#2DD4BF"),
    "sleeve_length": colors.HexColor("#F87171"),
    "inseam": colors.HexColor("#FACC15"),
}


def _draw_header_footer(c: canvas.Canvas, width: float, height: float, report_id: str, page_num: int, total_pages: int = 4):
    c.setFillColor(NAVY)
    c.rect(0, height - 22 * mm, width, 22 * mm, stroke=0, fill=1)

    c.setFillColor(CYAN_WIRE)
    c.rect(0, height - 23 * mm, width, 1 * mm, stroke=0, fill=1)

    c.setFillColor(WHITE)
    c.setFont("Helvetica-Bold", 15)
    c.drawString(16 * mm, height - 13 * mm, "SmartTailor 360")
    c.setFont("Helvetica", 8.5)
    c.setFillColor(colors.HexColor("#94A3B8"))
    c.drawString(16 * mm, height - 18 * mm, "AI-Powered Body Measurement & Fabric Estimation Report")

    c.setFillColor(WHITE)
    c.setFont("Helvetica-Bold", 9)
    c.drawRightString(width - 16 * mm, height - 13 * mm, f"Report ID: {report_id}")
    c.setFont("Helvetica", 8)
    c.setFillColor(colors.HexColor("#94A3B8"))
    c.drawRightString(width - 16 * mm, height - 18 * mm, datetime.now(timezone.utc).strftime("%d %b %Y, %H:%M UTC"))

    c.setStrokeColor(BORDER)
    c.setLineWidth(0.5)
    c.line(16 * mm, 15 * mm, width - 16 * mm, 15 * mm)
    c.setFillColor(MUTED)
    c.setFont("Helvetica", 7.5)
    c.drawString(16 * mm, 10 * mm, "SmartTailor 360 • Generated from CV Pose + Amazon BodyM ML & Pattern Geometry")
    c.drawRightString(width - 16 * mm, 10 * mm, f"Page {page_num} of {total_pages}")


def _draw_holographic_body(
    c: canvas.Canvas,
    cx: float,
    cy_bottom: float,
    scale: float,
    view: str = "front",
    gender: str = "male",
    clip_box: tuple = None,
):
    """Draw the 3D cyan-wireframe human figure matching the web 3D viewer."""
    c.saveState()
    if clip_box:
        bx, by, bw, bh, br = clip_box
        cp = c.beginPath()
        cp.roundRect(bx, by, bw, bh, br)
        c.clipPath(cp, stroke=0, fill=0)

    s = scale

    # Concentric radar rings behind the figure (clipped inside card)
    c.setStrokeColor(colors.HexColor("#13334C"))
    c.setLineWidth(0.6)
    for r in (18 * s, 30 * s, 42 * s, 54 * s):
        c.circle(cx, cy_bottom + 82 * s, r, stroke=1, fill=0)

    prefix = "wireframe_female_" if gender == "female" else "wireframe_"
    img_path = ASSETS_DIR / (f"{prefix}front.png" if view == "front" else f"{prefix}side.png")
    if img_path.exists():
        img_h = 166 * s
        img_w = img_h * (720.0 / 1120.0)
        max_w = 82 * mm if s > 0.75 * mm else 76 * mm
        if img_w > max_w:
            img_w = max_w
            img_h = img_w * (1120.0 / 720.0)
        c.drawImage(
            ImageReader(str(img_path)),
            cx - img_w / 2.0,
            cy_bottom,
            width=img_w,
            height=img_h,
            mask="auto",
            preserveAspectRatio=True,
        )
        c.restoreState()
        return (cx - img_w / 2.0, cy_bottom, img_w, img_h)

    c.setFillColor(CYAN_FILL)
    c.setStrokeColor(CYAN_WIRE)
    c.setLineWidth(0.9)

    if view == "front":
        sh_w = 24 * s if gender == "male" else 20 * s
        wa_w = 16 * s if gender == "male" else 14 * s
        hi_w = 19 * s if gender == "male" else 22 * s

        # Head & Neck
        c.circle(cx, cy_bottom + 148 * s, 9.5 * s, stroke=1, fill=1)
        c.rect(cx - 4 * s, cy_bottom + 132 * s, 8 * s, 7 * s, stroke=1, fill=1)

        # Torso
        p = c.beginPath()
        p.moveTo(cx - sh_w, cy_bottom + 130 * s)
        p.lineTo(cx + sh_w, cy_bottom + 130 * s)
        p.lineTo(cx + wa_w, cy_bottom + 92 * s)
        p.lineTo(cx + hi_w, cy_bottom + 72 * s)
        p.lineTo(cx - hi_w, cy_bottom + 72 * s)
        p.lineTo(cx - wa_w, cy_bottom + 92 * s)
        p.close()
        c.drawPath(p, stroke=1, fill=1)

        # Wireframe mesh grid lines on torso
        c.setStrokeColor(colors.HexColor("#38BDF8"))
        c.setLineWidth(0.45)
        for y_off in (82, 92, 102, 112, 122):
            c.line(cx - wa_w * 0.9, cy_bottom + y_off * s, cx + wa_w * 0.9, cy_bottom + y_off * s)
        for x_off in (-8, 0, 8):
            c.line(cx + x_off * s, cy_bottom + 73 * s, cx + x_off * s, cy_bottom + 129 * s)

        # Arms & Legs
        c.setStrokeColor(CYAN_WIRE)
        c.setLineWidth(0.9)
        c.roundRect(cx - sh_w - 8.5 * s, cy_bottom + 76 * s, 7.5 * s, 53 * s, 3 * s, stroke=1, fill=1)
        c.roundRect(cx + sh_w + 1 * s, cy_bottom + 76 * s, 7.5 * s, 53 * s, 3 * s, stroke=1, fill=1)
        c.roundRect(cx - hi_w + 1.5 * s, cy_bottom + 4 * s, 13.5 * s, 68 * s, 4 * s, stroke=1, fill=1)
        c.roundRect(cx + hi_w - 15 * s, cy_bottom + 4 * s, 13.5 * s, 68 * s, 4 * s, stroke=1, fill=1)
    else:
        c.circle(cx, cy_bottom + 148 * s, 9.5 * s, stroke=1, fill=1)
        c.rect(cx - 4 * s, cy_bottom + 132 * s, 8 * s, 7 * s, stroke=1, fill=1)
        p = c.beginPath()
        p.moveTo(cx - 11 * s, cy_bottom + 130 * s)
        p.lineTo(cx + 13 * s, cy_bottom + 130 * s)
        p.lineTo(cx + 9 * s, cy_bottom + 92 * s)
        p.lineTo(cx + 12 * s, cy_bottom + 72 * s)
        p.lineTo(cx - 10 * s, cy_bottom + 72 * s)
        p.lineTo(cx - 8 * s, cy_bottom + 92 * s)
        p.close()
        c.drawPath(p, stroke=1, fill=1)
        c.roundRect(cx - 7.5 * s, cy_bottom + 4 * s, 15 * s, 68 * s, 5 * s, stroke=1, fill=1)
        c.roundRect(cx - 4 * s, cy_bottom + 78 * s, 8 * s, 50 * s, 3 * s, stroke=1, fill=1)

    c.restoreState()


def generate_measurement_pdf(
    session_data: Dict[str, Any],
    measurements: List[Dict[str, Any]],
    garments: List[Dict[str, Any]],
) -> bytes:
    buf = io.BytesIO()
    width, height = A4
    c = canvas.Canvas(buf, pagesize=A4)
    report_id = session_data["report_id"]
    gender = session_data["gender"]
    m_lookup = {m["key"]: (m.get("corrected_cm") or m["estimated_cm"]) for m in measurements}

    # ---------------- PAGE 1: CUSTOMER SUMMARY ----------------
    _draw_header_footer(c, width, height, report_id, 1)

    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(16 * mm, height - 36 * mm, "Customer Profile & 3D Wireframe Overview")

    c.setFillColor(LIGHT_BG)
    c.setStrokeColor(BORDER)
    c.roundRect(16 * mm, height - 86 * mm, width - 32 * mm, 42 * mm, 4 * mm, stroke=1, fill=1)

    c.setFillColor(SLATE)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(22 * mm, height - 52 * mm, f"Customer: {session_data.get('customer_name') or 'Guest User'}")
    c.drawString(22 * mm, height - 60 * mm, f"Clothing Profile: {gender.title()}")
    c.drawString(22 * mm, height - 68 * mm, f"Height: {session_data['height_cm']} cm")
    c.drawString(22 * mm, height - 76 * mm, f"Weight: {session_data['weight_kg']} kg   |   Age: {session_data['age']} yrs")

    c.setFont("Helvetica", 9.5)
    c.drawString(110 * mm, height - 52 * mm, f"Preferred Unit: {session_data.get('unit_preference', 'cm').upper()}")
    c.drawString(110 * mm, height - 60 * mm, f"Analysis Engine: {session_data.get('analysis_mode') or 'cv_plus_ml'}")
    c.drawString(110 * mm, height - 68 * mm, f"Selected Garments: {len(garments)}")
    c.drawString(110 * mm, height - 76 * mm, f"Report Status: {session_data.get('status', 'completed').title()}")

    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 12)
    c.drawString(16 * mm, height - 98 * mm, "3D Holographic Body Schematics")

    # Dark holographic cards matching the 3D viewer
    c.setFillColor(CARD_DARK)
    c.setStrokeColor(CYAN_WIRE)
    c.roundRect(16 * mm, 52 * mm, 84 * mm, 128 * mm, 4 * mm, stroke=1, fill=1)
    c.roundRect(110 * mm, 52 * mm, 84 * mm, 128 * mm, 4 * mm, stroke=1, fill=1)

    _draw_holographic_body(
        c, 58 * mm, 64 * mm, 0.65 * mm, view="front", gender=gender,
        clip_box=(16 * mm, 52 * mm, 84 * mm, 128 * mm, 4 * mm),
    )
    _draw_holographic_body(
        c, 152 * mm, 64 * mm, 0.65 * mm, view="side", gender=gender,
        clip_box=(110 * mm, 52 * mm, 84 * mm, 128 * mm, 4 * mm),
    )

    c.setFillColor(CYAN_WIRE)
    c.setFont("Helvetica-Bold", 9)
    c.drawCentredString(58 * mm, 56 * mm, "FRONT 3D WIREFRAME")
    c.drawCentredString(152 * mm, 56 * mm, "SIDE 3D WIREFRAME")

    c.setFillColor(colors.HexColor("#EFF6FF"))
    c.setStrokeColor(ELECTRIC_BLUE)
    c.roundRect(16 * mm, 24 * mm, width - 32 * mm, 22 * mm, 3 * mm, stroke=1, fill=1)
    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 8.5)
    c.drawString(20 * mm, 39 * mm, "Measurement Methodology Notice")
    c.setFont("Helvetica", 8)
    c.setFillColor(SLATE)
    c.drawString(20 * mm, 33 * mm, "Dimensions are computed via height-calibrated Computer Vision silhouettes and our XGBoost model")
    c.drawString(20 * mm, 28 * mm, "trained on Amazon BodyM. Review any flagged uncertain dimensions before final cutting.")

    c.showPage()

    # ---------------- PAGE 2: VISUAL BODY MEASUREMENTS ----------------
    _draw_header_footer(c, width, height, report_id, 2)
    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(16 * mm, height - 36 * mm, "Visual Body Measurement Map")

    c.setFillColor(CARD_DARK)
    c.setStrokeColor(CYAN_WIRE)
    c.roundRect(16 * mm, 72 * mm, 86 * mm, 178 * mm, 4 * mm, stroke=1, fill=1)
    c.roundRect(108 * mm, 72 * mm, 86 * mm, 178 * mm, 4 * mm, stroke=1, fill=1)

    front_box = _draw_holographic_body(
        c, 59 * mm, 86 * mm, 0.92 * mm, view="front", gender=gender,
        clip_box=(16 * mm, 72 * mm, 86 * mm, 178 * mm, 4 * mm),
    )
    side_box = _draw_holographic_body(
        c, 151 * mm, 86 * mm, 0.92 * mm, view="side", gender=gender,
        clip_box=(108 * mm, 72 * mm, 86 * mm, 178 * mm, 4 * mm),
    )

    _, fy0, _, fh = front_box or (18 * mm, 86 * mm, 82 * mm, 127.5 * mm)
    _, sy0, _, sh = side_box or (110 * mm, 86 * mm, 82 * mm, 127.5 * mm)

    # Exact anatomical fractions matching wireframe_front.png & wireframe_side.png
    callouts = [
        ("neck_circumference", "Neck", fy0 + 0.819 * fh, 53 * mm, 65 * mm),
        ("shoulder_width", "Shoulder", fy0 + 0.775 * fh, 42 * mm, 76 * mm),
        ("chest_circumference", "Chest", fy0 + 0.720 * fh, 48 * mm, 70 * mm),
        ("waist_circumference", "Waist", fy0 + 0.606 * fh, 49 * mm, 69 * mm),
        ("hip_circumference", "Hip", fy0 + 0.524 * fh, 48 * mm, 70 * mm),
    ]
    for key, label, y_pos, x1, x2 in callouts:
        col = COLOR_MAP.get(key, CYAN_WIRE)
        c.setStrokeColor(col)
        c.setLineWidth(2.0)
        c.line(x1, y_pos, x2, y_pos)
        # Leader line to right-aligned label cleanly inside card
        c.setLineWidth(0.7)
        c.line(x2, y_pos, 75 * mm, y_pos)
        c.setFillColor(col)
        c.setFont("Helvetica-Bold", 7.5)
        val = m_lookup.get(key, 0.0)
        c.drawRightString(99.5 * mm, y_pos - 1 * mm, f"{label}: {val:.1f} cm")

    # Sleeve along angled A-pose arm
    c.setStrokeColor(COLOR_MAP["sleeve_length"])
    c.setLineWidth(2.0)
    c.line(44 * mm, fy0 + 0.755 * fh, 28 * mm, fy0 + 0.585 * fh)
    c.setFillColor(COLOR_MAP["sleeve_length"])
    c.setFont("Helvetica-Bold", 7.5)
    c.drawString(18.5 * mm, fy0 + 0.665 * fh, f"Sleeve: {m_lookup.get('sleeve_length', 0):.1f} cm")

    # Inseam along inner leg
    c.setStrokeColor(COLOR_MAP["inseam"])
    c.setLineWidth(2.0)
    c.line(60.5 * mm, fy0 + 0.480 * fh, 66.5 * mm, fy0 + 0.115 * fh)
    c.setFillColor(COLOR_MAP["inseam"])
    c.drawString(68 * mm, fy0 + 0.285 * fh, f"Inseam: {m_lookup.get('inseam', 0):.1f} cm")

    # Side view horizontal callouts aligned to exact chest/waist/hip heights
    for key, y_pos in [
        ("chest_circumference", sy0 + 0.720 * sh),
        ("waist_circumference", sy0 + 0.606 * sh),
        ("hip_circumference", sy0 + 0.524 * sh),
    ]:
        col = COLOR_MAP.get(key, CYAN_WIRE)
        c.setStrokeColor(col)
        c.setLineWidth(2.0)
        c.line(142 * mm, y_pos, 160 * mm, y_pos)
        c.setFillColor(col)
        c.setFont("Helvetica-Bold", 7.5)
        c.drawRightString(191 * mm, y_pos - 1 * mm, f"{m_lookup.get(key, 0):.1f} cm")

    c.setFillColor(CYAN_WIRE)
    c.setFont("Helvetica-Bold", 8.5)
    c.drawCentredString(59 * mm, 76 * mm, "FRONT MEASUREMENT MAP")
    c.drawCentredString(151 * mm, 76 * mm, "SIDE MEASUREMENT MAP")

    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(16 * mm, 62 * mm, "Measurement Color Legend")
    legend_items = [
        ("Chest Circumference", "chest_circumference"),
        ("Waist Circumference", "waist_circumference"),
        ("Hip Circumference", "hip_circumference"),
        ("Shoulder Width", "shoulder_width"),
        ("Neck Circumference", "neck_circumference"),
        ("Sleeve Length", "sleeve_length"),
        ("Inseam", "inseam"),
    ]
    for idx, (lbl, k) in enumerate(legend_items):
        col_idx = idx % 3
        row_idx = idx // 3
        lx = 16 * mm + col_idx * 60 * mm
        ly = 52 * mm - row_idx * 10 * mm
        c.setFillColor(COLOR_MAP[k])
        c.rect(lx, ly, 4 * mm, 4 * mm, stroke=0, fill=1)
        c.setFillColor(SLATE)
        c.setFont("Helvetica", 8.5)
        c.drawString(lx + 6 * mm, ly + 0.8 * mm, f"{lbl}: {m_lookup.get(k, 0):.1f} cm")

    c.showPage()

    # ---------------- PAGE 3: MEASUREMENT TABLES ----------------
    _draw_header_footer(c, width, height, report_id, 3)
    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(16 * mm, height - 36 * mm, "Detailed Body Measurements")

    def _draw_table(title: str, rows_data: List[Dict[str, Any]], top_y: float) -> float:
        c.setFillColor(NAVY)
        c.setFont("Helvetica-Bold", 11.5)
        c.drawString(16 * mm, top_y, title)

        table_data = [["Measurement", "Estimated (cm)", "Corrected (cm)", "Method", "Status"]]
        for m in rows_data:
            corr = f"{m['corrected_cm']:.1f}" if m.get("corrected_cm") is not None else "—"
            table_data.append([
                m["name"],
                f"{m['estimated_cm']:.1f} cm",
                corr,
                m["method"].replace("_", " ").title(),
                m["confidence_status"].replace("_", " ").title(),
            ])

        t = Table(table_data, colWidths=[52 * mm, 30 * mm, 30 * mm, 38 * mm, 28 * mm])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, 0), 8.5),
            ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
            ("FONTSIZE", (0, 1), (-1, -1), 8.5),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, LIGHT_BG]),
            ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
            ("ALIGN", (1, 1), (2, -1), "RIGHT"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]))
        _, th = t.wrapOn(c, width - 32 * mm, height)
        t.drawOn(c, 16 * mm, top_y - 6 * mm - th)
        return top_y - 16 * mm - th

    upper = [m for m in measurements if m["category"] == "upper_body"]
    lower = [m for m in measurements if m["category"] == "lower_body"]

    next_y = _draw_table("Upper Body Measurements", upper, height - 48 * mm)
    _draw_table("Lower Body Measurements", lower, next_y)

    c.showPage()

    # ---------------- PAGE 4: CLOTHING & FABRIC REPORT ----------------
    _draw_header_footer(c, width, height, report_id, 4)
    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(16 * mm, height - 36 * mm, "Clothing Recommendations & Fabric Estimation")

    if garments:
        g_rows = [["Garment", "Design", "Fit", "Size", "Width", "Est. Fabric", "Extra Allow."]]
        total_fabric = 0.0
        for g in garments:
            total_fabric += float(g.get("estimated_fabric_meters") or 0.0)
            g_rows.append([
                g["garment_label"],
                g["design"],
                g["fit_preference"].title(),
                g.get("recommended_size") or "M",
                f"{int(g['fabric_width_inches'])}\"",
                f"{g['estimated_fabric_meters']:.2f} m",
                f"+{g['extra_allowance_meters']:.2f} m",
            ])

        gt = Table(g_rows, colWidths=[34 * mm, 36 * mm, 20 * mm, 16 * mm, 16 * mm, 28 * mm, 28 * mm])
        gt.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, 0), 8.5),
            ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
            ("FONTSIZE", (0, 1), (-1, -1), 8.5),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, LIGHT_BG]),
            ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
            ("ALIGN", (3, 1), (-1, -1), "CENTER"),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ]))
        _, gth = gt.wrapOn(c, width - 32 * mm, height)
        gt.drawOn(c, 16 * mm, height - 52 * mm - gth)

        summary_y = height - 68 * mm - gth
        c.setFillColor(NAVY)
        c.roundRect(16 * mm, summary_y - 24 * mm, width - 32 * mm, 26 * mm, 4 * mm, stroke=0, fill=1)
        c.setFillColor(WHITE)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(22 * mm, summary_y - 9 * mm, "Total Estimated Fabric Requirement")
        c.setFont("Helvetica", 9)
        c.setFillColor(colors.HexColor("#CBD5E1"))
        c.drawString(22 * mm, summary_y - 17 * mm, "Includes configured seam & cutting allowances across selected garments.")
        c.setFillColor(CYAN_WIRE)
        c.setFont("Helvetica-Bold", 20)
        c.drawRightString(width - 22 * mm, summary_y - 15 * mm, f"{total_fabric:.2f} meters")
    else:
        c.setFillColor(MUTED)
        c.setFont("Helvetica", 11)
        c.drawString(16 * mm, height - 54 * mm, "No garments were selected for this measurement session.")

    c.showPage()
    c.save()
    return buf.getvalue()
