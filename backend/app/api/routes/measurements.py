from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.database.models import BodyMeasurement, MeasurementSession
from app.schemas.schemas import MeasurementsBulkUpdate

router = APIRouter(prefix="/sessions/{session_id}/measurements", tags=["Measurements"])


@router.get("")
def get_measurements(session_id: str, db: Session = Depends(get_db)):
    session = db.query(MeasurementSession).filter(MeasurementSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Measurement session not found.")
    return {
        "session_id": session_id,
        "analysis_mode": session.analysis_mode,
        "warnings": session.warnings or [],
        "measurements": [
            {
                "id": m.id,
                "key": m.key,
                "name": m.name,
                "category": m.category,
                "estimated_cm": m.estimated_cm,
                "corrected_cm": m.corrected_cm,
                "effective_cm": m.corrected_cm if m.corrected_cm is not None else m.estimated_cm,
                "method": m.method,
                "confidence_status": m.confidence_status,
                "confidence_note": m.confidence_note,
                "color_hex": m.color_hex,
            }
            for m in session.measurements
        ],
    }


@router.patch("")
def update_measurements(session_id: str, payload: MeasurementsBulkUpdate, db: Session = Depends(get_db)):
    session = db.query(MeasurementSession).filter(MeasurementSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Measurement session not found.")

    rows = {m.key: m for m in session.measurements}
    for upd in payload.updates:
        if upd.key in rows:
            row = rows[upd.key]
            row.corrected_cm = upd.corrected_cm
            if upd.corrected_cm is not None:
                row.confidence_status = "manually_corrected"
                row.confidence_note = "Manually verified/corrected by user."

    db.commit()
    db.refresh(session)
    return get_measurements(session_id, db)
