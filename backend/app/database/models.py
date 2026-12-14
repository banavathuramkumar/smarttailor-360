from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import relationship
from app.database.db import Base


def utc_now():
    return datetime.now(timezone.utc)


class MeasurementSession(Base):
    __tablename__ = "measurement_sessions"

    id = Column(String(36), primary_key=True, index=True)
    report_id = Column(String(32), unique=True, index=True, nullable=False)
    customer_name = Column(String(120), nullable=True, default="Guest User")
    gender = Column(String(16), nullable=False)  # "male" | "female"
    height_cm = Column(Float, nullable=False)
    weight_kg = Column(Float, nullable=False)
    age = Column(Integer, nullable=False)
    unit_preference = Column(String(8), nullable=False, default="cm")  # "cm" | "in"

    consent_given = Column(Boolean, nullable=False, default=False)
    save_profile = Column(Boolean, nullable=False, default=False)
    status = Column(String(32), nullable=False, default="created")
    analysis_mode = Column(String(32), nullable=True)
    warnings = Column(JSON, nullable=False, default=list)

    front_image_path = Column(String(512), nullable=True)
    side_image_path = Column(String(512), nullable=True)
    front_image_deleted = Column(Boolean, nullable=False, default=False)
    side_image_deleted = Column(Boolean, nullable=False, default=False)

    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)

    measurements = relationship(
        "BodyMeasurement",
        back_populates="session",
        cascade="all, delete-orphan",
        order_by="BodyMeasurement.id",
    )
    garments = relationship(
        "GarmentSelection",
        back_populates="session",
        cascade="all, delete-orphan",
        order_by="GarmentSelection.id",
    )
    analysis_artifact = relationship(
        "AnalysisArtifact",
        back_populates="session",
        uselist=False,
        cascade="all, delete-orphan",
    )


class BodyMeasurement(Base):
    __tablename__ = "body_measurements"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(36), ForeignKey("measurement_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    key = Column(String(48), nullable=False)
    name = Column(String(80), nullable=False)
    category = Column(String(24), nullable=False)  # "upper_body" | "lower_body"
    estimated_cm = Column(Float, nullable=False)
    corrected_cm = Column(Float, nullable=True)
    method = Column(String(40), nullable=False)  # direct_geometric | ml_predicted | 3d_reconstructed | anthropometric_estimate
    confidence_status = Column(String(32), nullable=False)  # verified | estimated | uncertain | manually_corrected
    confidence_note = Column(Text, nullable=True)
    color_hex = Column(String(16), nullable=True)

    session = relationship("MeasurementSession", back_populates="measurements")


class GarmentSelection(Base):
    __tablename__ = "garment_selections"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(36), ForeignKey("measurement_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    garment_type = Column(String(64), nullable=False)
    garment_label = Column(String(80), nullable=False)
    design = Column(String(64), nullable=False)
    sleeve_type = Column(String(48), nullable=False)
    fit_preference = Column(String(32), nullable=False)
    length_preference = Column(String(32), nullable=False)
    fabric_width_inches = Column(Float, nullable=False, default=44.0)
    seam_allowance_cm = Column(Float, nullable=False, default=1.5)
    cutting_allowance_pct = Column(Float, nullable=False, default=10.0)

    recommended_size = Column(String(16), nullable=True)
    estimated_fabric_meters = Column(Float, nullable=True)
    extra_allowance_meters = Column(Float, nullable=True)
    cutting_wastage_pct = Column(Float, nullable=True)
    calculation_breakdown = Column(JSON, nullable=True)

    session = relationship("MeasurementSession", back_populates="garments")


class AnalysisArtifact(Base):
    __tablename__ = "analysis_artifacts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(36), ForeignKey("measurement_sessions.id", ondelete="CASCADE"), unique=True, nullable=False)
    front_quality = Column(JSON, nullable=True)
    side_quality = Column(JSON, nullable=True)
    front_landmarks = Column(JSON, nullable=True)
    side_landmarks = Column(JSON, nullable=True)
    processing_stages = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    session = relationship("MeasurementSession", back_populates="analysis_artifact")
