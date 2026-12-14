from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.database.models import MeasurementSession
from app.services.pdf_generator import generate_measurement_pdf

router = APIRouter(prefix="/sessions/{session_id}/report", tags=["PDF Reports"])


@router.get("/pdf")
def download_pdf_report(session_id: str, db: Session = Depends(get_db)):
    session = db.query(MeasurementSession).filter(MeasurementSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Measurement session not found.")

    session_data = {
        "id": session.id,
        "report_id": session.report_id,
        "customer_name": session.customer_name,
        "gender": session.gender,
        "height_cm": session.height_cm,
        "weight_kg": session.weight_kg,
        "age": session.age,
        "unit_preference": session.unit_preference,
        "analysis_mode": session.analysis_mode,
        "status": session.status,
    }
    measurements_data = [
        {
            "key": m.key,
            "name": m.name,
            "category": m.category,
            "estimated_cm": m.estimated_cm,
            "corrected_cm": m.corrected_cm,
            "method": m.method,
            "confidence_status": m.confidence_status,
        }
        for m in session.measurements
    ]
    garments_data = [
        {
            "garment_type": g.garment_type,
            "garment_label": g.garment_label,
            "design": g.design,
            "sleeve_type": g.sleeve_type,
            "fit_preference": g.fit_preference,
            "recommended_size": g.recommended_size,
            "fabric_width_inches": g.fabric_width_inches,
            "estimated_fabric_meters": g.estimated_fabric_meters or 0.0,
            "extra_allowance_meters": g.extra_allowance_meters or 0.0,
        }
        for g in session.garments
    ]

    pdf_bytes = generate_measurement_pdf(session_data, measurements_data, garments_data)
    filename = f"SmartTailor360_{session.report_id}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Cache-Control": "no-store",
        },
    )
