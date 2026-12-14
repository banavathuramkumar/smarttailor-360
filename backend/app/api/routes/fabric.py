from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.database.models import MeasurementSession
from app.schemas.schemas import GarmentConfigInput
from app.services.fabric_estimation import estimate_garment_fabric

router = APIRouter(prefix="/fabric", tags=["Fabric Estimation"])


@router.post("/estimate/{session_id}")
def preview_fabric_estimate(
    session_id: str,
    payload: GarmentConfigInput,
    db: Session = Depends(get_db),
):
    session = db.query(MeasurementSession).filter(MeasurementSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Measurement session not found.")

    effective_measurements = {
        m.key: (m.corrected_cm if m.corrected_cm is not None else m.estimated_cm)
        for m in session.measurements
    }

    return estimate_garment_fabric(
        gender=session.gender,
        measurements=effective_measurements,
        garment_type=payload.garment_type,
        design=payload.design,
        sleeve_type=payload.sleeve_type,
        fit_preference=payload.fit_preference,
        length_preference=payload.length_preference,
        fabric_width_inches=payload.fabric_width_inches,
        seam_allowance_cm=payload.seam_allowance_cm,
        cutting_allowance_pct=payload.cutting_allowance_pct,
    )
