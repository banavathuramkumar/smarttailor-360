from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.security import generate_report_id, generate_session_id, secure_delete_file
from app.database.db import get_db
from app.database.models import MeasurementSession
from app.schemas.schemas import ConsentUpdate, SessionCreate, SessionResponse
from pathlib import Path

router = APIRouter(prefix="/sessions", tags=["Profiles & Sessions"])


def _serialize_session(session: MeasurementSession) -> dict:
    return {
        "id": session.id,
        "report_id": session.report_id,
        "customer_name": session.customer_name,
        "gender": session.gender,
        "height_cm": session.height_cm,
        "weight_kg": session.weight_kg,
        "age": session.age,
        "unit_preference": session.unit_preference,
        "consent_given": session.consent_given,
        "save_profile": session.save_profile,
        "status": session.status,
        "analysis_mode": session.analysis_mode,
        "warnings": session.warnings or [],
        "front_image_deleted": session.front_image_deleted,
        "side_image_deleted": session.side_image_deleted,
        "created_at": session.created_at,
        "updated_at": session.updated_at,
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
        "garments": [
            {
                "id": g.id,
                "garment_type": g.garment_type,
                "garment_label": g.garment_label,
                "design": g.design,
                "sleeve_type": g.sleeve_type,
                "fit_preference": g.fit_preference,
                "length_preference": g.length_preference,
                "fabric_width_inches": g.fabric_width_inches,
                "seam_allowance_cm": g.seam_allowance_cm,
                "cutting_allowance_pct": g.cutting_allowance_pct,
                "recommended_size": g.recommended_size or "M",
                "estimated_fabric_meters": g.estimated_fabric_meters or 0.0,
                "extra_allowance_meters": g.extra_allowance_meters or 0.0,
                "cutting_wastage_pct": g.cutting_wastage_pct,
                "calculation_breakdown": g.calculation_breakdown or {},
            }
            for g in session.garments
        ],
    }


@router.post("", response_model=SessionResponse, status_code=status.HTTP_201_CREATED)
def create_session(payload: SessionCreate, db: Session = Depends(get_db)):
    session = MeasurementSession(
        id=generate_session_id(),
        report_id=generate_report_id(),
        customer_name=payload.customer_name or "Guest User",
        gender=payload.gender,
        height_cm=payload.height_cm,
        weight_kg=payload.weight_kg,
        age=payload.age,
        unit_preference=payload.unit_preference,
        consent_given=payload.consent_given,
        save_profile=payload.save_profile,
        status="created",
        warnings=[],
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return _serialize_session(session)


@router.get("", response_model=List[SessionResponse])
def list_sessions(
    search: str = Query(default="", max_length=80),
    gender: str = Query(default="", max_length=16),
    db: Session = Depends(get_db),
):
    query = db.query(MeasurementSession).order_by(MeasurementSession.created_at.desc())
    if gender in ("male", "female"):
        query = query.filter(MeasurementSession.gender == gender)
    sessions = query.limit(50).all()
    if search.strip():
        q = search.strip().lower()
        sessions = [
            s for s in sessions
            if q in (s.customer_name or "").lower() or q in s.report_id.lower()
        ]
    return [_serialize_session(s) for s in sessions]


@router.get("/{session_id}", response_model=SessionResponse)
def get_session(session_id: str, db: Session = Depends(get_db)):
    session = db.query(MeasurementSession).filter(MeasurementSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Measurement session not found.")
    return _serialize_session(session)


@router.patch("/{session_id}/consent", response_model=SessionResponse)
def update_consent(session_id: str, payload: ConsentUpdate, db: Session = Depends(get_db)):
    session = db.query(MeasurementSession).filter(MeasurementSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Measurement session not found.")
    session.consent_given = payload.consent_given
    session.save_profile = payload.save_profile
    db.commit()
    db.refresh(session)
    return _serialize_session(session)


@router.delete("/{session_id}", status_code=status.HTTP_200_OK)
def delete_session(session_id: str, db: Session = Depends(get_db)):
    session = db.query(MeasurementSession).filter(MeasurementSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Measurement session not found.")
    if session.front_image_path:
        secure_delete_file(Path(session.front_image_path))
    if session.side_image_path:
        secure_delete_file(Path(session.side_image_path))
    db.delete(session)
    db.commit()
    return {"deleted": True, "session_id": session_id}
