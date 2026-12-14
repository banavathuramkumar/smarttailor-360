from pathlib import Path
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.config import TEMP_UPLOAD_DIR
from app.core.security import secure_delete_file, validate_and_read_image
from app.database.db import get_db
from app.database.models import AnalysisArtifact, MeasurementSession
from app.services.image_preprocessing import preprocess_image_bytes
from app.services.image_validation import validate_body_image

router = APIRouter(prefix="/sessions/{session_id}/upload", tags=["Image Upload & Validation"])


@router.post("")
async def upload_body_images(
    session_id: str,
    consent_given: bool = Form(...),
    save_profile: bool = Form(False),
    front_image: UploadFile = File(...),
    side_image: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    session = db.query(MeasurementSession).filter(MeasurementSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Measurement session not found.")

    if not consent_given:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Explicit user consent is required before uploading or processing body photographs.",
        )

    session.consent_given = True
    session.save_profile = save_profile

    front_bytes, front_ext = await validate_and_read_image(front_image)
    side_bytes, side_ext = await validate_and_read_image(side_image)

    # Preprocess and validate both images via CV pipeline
    front_rgb, front_bgr, front_orig, front_proc = preprocess_image_bytes(front_bytes)
    side_rgb, side_bgr, side_orig, side_proc = preprocess_image_bytes(side_bytes)

    front_q = validate_body_image(front_rgb, front_bgr, view="front")
    side_q = validate_body_image(side_rgb, side_bgr, view="side")

    front_pose = front_q.pop("pose_result", {})
    side_pose = side_q.pop("pose_result", {})

    # Store temporarily for Step 5 analysis (never expose private paths)
    session_dir = TEMP_UPLOAD_DIR / session_id
    session_dir.mkdir(parents=True, exist_ok=True)
    front_path = session_dir / f"front{front_ext}"
    side_path = session_dir / f"side{side_ext}"
    front_path.write_bytes(front_bytes)
    side_path.write_bytes(side_bytes)

    session.front_image_path = str(front_path)
    session.side_image_path = str(side_path)
    session.front_image_deleted = False
    session.side_image_deleted = False

    both_passed = front_q["passed"] and side_q["passed"]
    session.status = "validated" if both_passed else "validation_failed"

    artifact = db.query(AnalysisArtifact).filter(AnalysisArtifact.session_id == session_id).first()
    if not artifact:
        artifact = AnalysisArtifact(session_id=session_id)
        db.add(artifact)

    artifact.front_quality = front_q
    artifact.side_quality = side_q
    artifact.front_landmarks = front_pose.get("landmarks", {})
    artifact.side_landmarks = side_pose.get("landmarks", {})

    db.commit()

    return {
        "session_id": session_id,
        "status": session.status,
        "can_proceed": both_passed,
        "front_quality": front_q,
        "side_quality": side_q,
        "front_pose_preview": front_pose.get("overlay_b64"),
        "side_pose_preview": side_pose.get("overlay_b64"),
        "front_dimensions": {"original": front_orig, "processed": front_proc},
        "side_dimensions": {"original": side_orig, "processed": side_proc},
    }


@router.delete("/images")
def purge_uploaded_images(session_id: str, db: Session = Depends(get_db)):
    session = db.query(MeasurementSession).filter(MeasurementSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Measurement session not found.")

    if session.front_image_path:
        secure_delete_file(Path(session.front_image_path))
        session.front_image_path = None
        session.front_image_deleted = True
    if session.side_image_path:
        secure_delete_file(Path(session.side_image_path))
        session.side_image_path = None
        session.side_image_deleted = True

    db.commit()
    return {"purged": True, "session_id": session_id}
