from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.database.models import GarmentSelection, MeasurementSession
from app.schemas.schemas import GarmentSelectionBulkInput
from app.services.clothing_recommendation import GARMENT_CATALOG
from app.services.fabric_estimation import estimate_garment_fabric

router = APIRouter(tags=["Garments & Catalog"])


@router.get("/garments/catalog")
def get_garment_catalog(gender: str = "male"):
    if gender not in ("male", "female"):
        raise HTTPException(status_code=400, detail="Gender must be 'male' or 'female'.")
    return {"gender": gender, "categories": GARMENT_CATALOG[gender]}


@router.post("/sessions/{session_id}/garments")
def save_session_garments(
    session_id: str,
    payload: GarmentSelectionBulkInput,
    db: Session = Depends(get_db),
):
    session = db.query(MeasurementSession).filter(MeasurementSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Measurement session not found.")

    effective_measurements = {
        m.key: (m.corrected_cm if m.corrected_cm is not None else m.estimated_cm)
        for m in session.measurements
    }

    db.query(GarmentSelection).filter(GarmentSelection.session_id == session_id).delete()

    saved_items = []
    total_fabric = 0.0
    for g in payload.garments:
        est = estimate_garment_fabric(
            gender=session.gender,
            measurements=effective_measurements,
            garment_type=g.garment_type,
            design=g.design,
            sleeve_type=g.sleeve_type,
            fit_preference=g.fit_preference,
            length_preference=g.length_preference,
            fabric_width_inches=g.fabric_width_inches,
            seam_allowance_cm=g.seam_allowance_cm,
            cutting_allowance_pct=g.cutting_allowance_pct,
        )
        row = GarmentSelection(
            session_id=session_id,
            garment_type=est["garment_type"],
            garment_label=est["garment_label"],
            design=est["design"],
            sleeve_type=est["sleeve_type"],
            fit_preference=est["fit_preference"],
            length_preference=est["length_preference"],
            fabric_width_inches=est["fabric_width_inches"],
            seam_allowance_cm=est["seam_allowance_cm"],
            cutting_allowance_pct=est["cutting_allowance_pct"],
            recommended_size=est["recommended_size"],
            estimated_fabric_meters=est["estimated_fabric_meters"],
            extra_allowance_meters=est["extra_allowance_meters"],
            cutting_wastage_pct=est["cutting_wastage_pct"],
            calculation_breakdown=est["calculation_breakdown"],
        )
        db.add(row)
        total_fabric += est["estimated_fabric_meters"]
        saved_items.append(est)

    session.status = "completed"
    db.commit()

    return {
        "session_id": session_id,
        "garments": saved_items,
        "total_fabric_meters": round(total_fabric, 2),
    }
