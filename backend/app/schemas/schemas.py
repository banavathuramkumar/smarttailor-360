from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, field_validator


class SessionCreate(BaseModel):
    customer_name: Optional[str] = Field(default="Guest User", max_length=120)
    gender: str = Field(..., pattern="^(male|female)$")
    height_cm: float = Field(..., ge=100.0, le=240.0)
    weight_kg: float = Field(..., ge=25.0, le=250.0)
    age: int = Field(..., ge=10, le=110)
    unit_preference: str = Field(default="cm", pattern="^(cm|in)$")
    consent_given: bool = Field(default=False)
    save_profile: bool = Field(default=False)


class ConsentUpdate(BaseModel):
    consent_given: bool
    save_profile: bool = False


class MeasurementItem(BaseModel):
    id: int
    key: str
    name: str
    category: str
    estimated_cm: float
    corrected_cm: Optional[float] = None
    effective_cm: float
    method: str
    confidence_status: str
    confidence_note: Optional[str] = None
    color_hex: Optional[str] = None


class MeasurementUpdateItem(BaseModel):
    key: str
    corrected_cm: Optional[float] = Field(default=None, ge=10.0, le=250.0)


class MeasurementsBulkUpdate(BaseModel):
    updates: List[MeasurementUpdateItem]


class GarmentConfigInput(BaseModel):
    garment_type: str
    design: str = "classic"
    sleeve_type: str = "full"
    fit_preference: str = Field(default="regular", pattern="^(slim|regular|relaxed|loose)$")
    length_preference: str = Field(default="standard", pattern="^(short|standard|long)$")
    fabric_width_inches: float = Field(default=44.0, ge=36.0, le=64.0)
    seam_allowance_cm: float = Field(default=1.5, ge=0.5, le=4.0)
    cutting_allowance_pct: float = Field(default=10.0, ge=0.0, le=25.0)


class GarmentSelectionBulkInput(BaseModel):
    garments: List[GarmentConfigInput]


class GarmentEstimateResponse(BaseModel):
    id: Optional[int] = None
    garment_type: str
    garment_label: str
    design: str
    sleeve_type: str
    fit_preference: str
    length_preference: str
    fabric_width_inches: float
    seam_allowance_cm: float
    cutting_allowance_pct: float
    recommended_size: str
    estimated_fabric_meters: float
    extra_allowance_meters: float
    cutting_wastage_pct: Optional[float] = None
    calculation_breakdown: Dict[str, Any]


class ImageQualityCheck(BaseModel):
    view: str
    passed: bool
    blur_score: float
    brightness_score: float
    contrast_score: float
    full_body_visible: bool
    landmarks_detected: bool
    posture_ok: bool
    issues: List[str]
    recommendations: List[str]


class ProcessingStage(BaseModel):
    stage: int
    label: str
    status: str
    detail: Optional[str] = None


class SessionResponse(BaseModel):
    id: str
    report_id: str
    customer_name: Optional[str]
    gender: str
    height_cm: float
    weight_kg: float
    age: int
    unit_preference: str
    consent_given: bool
    save_profile: bool
    status: str
    analysis_mode: Optional[str] = None
    warnings: List[str] = []
    front_image_deleted: bool = False
    side_image_deleted: bool = False
    created_at: datetime
    updated_at: datetime
    measurements: List[MeasurementItem] = []
    garments: List[GarmentEstimateResponse] = []

    @field_validator("warnings", mode="before")
    @classmethod
    def ensure_list(cls, v):
        return v or []
