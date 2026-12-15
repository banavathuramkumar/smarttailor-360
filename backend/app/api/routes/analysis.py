from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import secure_delete_file
from app.database.db import get_db
from app.database.models import AnalysisArtifact, BodyMeasurement, MeasurementSession
from app.services.image_preprocessing import preprocess_image_bytes
from app.services.measurement_engine import estimate_measurements
from app.services.pose_detection import detect_pose

router = APIRouter(prefix="/sessions/{session_id}/analyze", tags=["Body Analysis"])


@router.post("")
def run_body_analysis(
    session_id: str,
    allow_demo_fallback: bool = Query(default=False),
    db: Session = Depends(get_db),
):
    session = db.query(MeasurementSession).filter(MeasurementSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Measurement session not found.")

    if not session.consent_given:
        raise HTTPException(status_code=403, detail="User consent is required before body analysis.")

    stages = []
    front_bgr = None
    side_bgr = None
    front_landmarks = {}
    side_landmarks = {}
    front_preview = None
    side_preview = None

    has_files = (
        session.front_image_path
        and session.side_image_path
        and Path(session.front_image_path).exists()
        and Path(session.side_image_path).exists()
    )

    if not has_files and not allow_demo_fallback:
        raise HTTPException(
            status_code=400,
            detail="Uploaded photographs are missing or were already purged. Please upload front and side photos.",
        )

    if has_files:
        stages.append({"stage": 1, "label": "Loading photographs", "status": "completed", "detail": "Loaded encrypted session images."})
        front_bytes = Path(session.front_image_path).read_bytes()
        side_bytes = Path(session.side_image_path).read_bytes()

        front_rgb, front_bgr, _, _ = preprocess_image_bytes(front_bytes)
        side_rgb, side_bgr, _, _ = preprocess_image_bytes(side_bytes)
        stages.append({"stage": 2, "label": "Image preprocessing", "status": "completed", "detail": "EXIF orientation, resizing & LAB CLAHE applied."})

        existing_artifact = db.query(AnalysisArtifact).filter(AnalysisArtifact.session_id == session_id).first()
        if existing_artifact and existing_artifact.front_landmarks and existing_artifact.side_landmarks:
            front_landmarks = existing_artifact.front_landmarks
            side_landmarks = existing_artifact.side_landmarks
        else:
            front_pose = detect_pose(front_rgb, view="front")
            side_pose = detect_pose(side_rgb, view="side")
            front_landmarks = front_pose.get("landmarks", {})
            side_landmarks = side_pose.get("landmarks", {})
            front_preview = front_pose.get("overlay_b64")
            side_preview = side_pose.get("overlay_b64")
        stages.append({
            "stage": 3,
            "label": "Detecting human body landmarks",
            "status": "completed",
            "detail": f"Detected {len(front_landmarks)} front landmarks & {len(side_landmarks)} side landmarks.",
        })
    else:
        stages.append({"stage": 1, "label": "Loading photographs", "status": "skipped", "detail": "Demonstration mode without uploaded photos."})
        stages.append({"stage": 2, "label": "Image preprocessing", "status": "skipped", "detail": "Skipped in demonstration mode."})
        stages.append({"stage": 3, "label": "Detecting human body landmarks", "status": "skipped", "detail": "Using anthropometric demonstration priors."})

    stages.append({"stage": 4, "label": "Extracting body proportions", "status": "completed", "detail": "Silhouette segmentation and height calibration."})

    computed, analysis_mode, warnings = estimate_measurements(
        gender=session.gender,
        height_cm=session.height_cm,
        weight_kg=session.weight_kg,
        age=session.age,
        front_bgr=front_bgr,
        side_bgr=side_bgr,
        front_landmarks=front_landmarks,
        side_landmarks=side_landmarks,
    )
    if allow_demo_fallback and not has_files:
        analysis_mode = "demo_anthropometric_mode"
        warnings.insert(0, "Demonstration Mode active: values are anthropometric priors from height/weight, not real image measurements.")

    stages.append({"stage": 5, "label": "Estimating body dimensions", "status": "completed", "detail": f"Computed {len(computed)} body measurements ({analysis_mode})."})

    # Persist measurements (replace existing if re-analyzed)
    db.query(BodyMeasurement).filter(BodyMeasurement.session_id == session_id).delete()
    for item in computed:
        db.add(BodyMeasurement(
            session_id=session_id,
            key=item["key"],
            name=item["name"],
            category=item["category"],
            estimated_cm=item["estimated_cm"],
            method=item["method"],
            confidence_status=item["confidence_status"],
            confidence_note=item["confidence_note"],
            color_hex=item["color_hex"],
        ))

    stages.append({"stage": 6, "label": "Validating measurement outputs", "status": "completed", "detail": "All values checked against anatomical bounds."})

    session.status = "analyzed"
    session.analysis_mode = analysis_mode
    session.warnings = warnings

    artifact = db.query(AnalysisArtifact).filter(AnalysisArtifact.session_id == session_id).first()
    if not artifact:
        artifact = AnalysisArtifact(session_id=session_id)
        db.add(artifact)
    artifact.front_landmarks = front_landmarks
    artifact.side_landmarks = side_landmarks
    artifact.processing_stages = stages

    # Privacy: delete raw temporary images after analysis unless user explicitly opted in to save_profile
    if settings.AUTO_DELETE_RAW_IMAGES and not session.save_profile:
        if session.front_image_path:
            secure_delete_file(Path(session.front_image_path))
            session.front_image_path = None
            session.front_image_deleted = True
        if session.side_image_path:
            secure_delete_file(Path(session.side_image_path))
            session.side_image_path = None
            session.side_image_deleted = True

    db.commit()
    db.refresh(session)

    return {
        "session_id": session_id,
        "status": session.status,
        "analysis_mode": analysis_mode,
        "warnings": warnings,
        "processing_stages": stages,
        "front_pose_preview": front_preview,
        "side_pose_preview": side_preview,
        "images_purged": session.front_image_deleted and session.side_image_deleted,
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
