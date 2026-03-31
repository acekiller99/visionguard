from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


# --- Auth ---
class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    sub: str
    exp: int


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


# --- User ---
class UserBase(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=1, max_length=200)
    role: str = Field(default="viewer", pattern=r"^(admin|operator|viewer)$")


class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=128)


class UserResponse(UserBase):
    id: UUID
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


# --- Camera ---
class CameraBase(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    location_description: str | None = Field(default=None, max_length=500)
    stream_url: str = Field(min_length=1, max_length=500)
    stream_type: str = Field(pattern=r"^(rtsp|usb|http|file)$")
    device_index: int | None = None
    resolution_width: int = Field(default=1920, ge=160, le=7680)
    resolution_height: int = Field(default=1080, ge=120, le=4320)
    fps: int = Field(default=30, ge=1, le=120)
    process_fps: int = Field(default=10, ge=1, le=60)
    detection_model: str = Field(default="yolo-nas-s", max_length=50)
    confidence_threshold: float = Field(default=0.5, ge=0.0, le=1.0)
    enabled_detections: list[str] = Field(default=["person", "car"])
    is_active: bool = True
    is_recording: bool = False
    snapshot_interval_seconds: int = Field(default=60, ge=1)


class CameraCreate(CameraBase):
    pass


class CameraUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    location_description: str | None = None
    stream_url: str | None = Field(default=None, min_length=1, max_length=500)
    stream_type: str | None = Field(default=None, pattern=r"^(rtsp|usb|http|file)$")
    device_index: int | None = None
    resolution_width: int | None = Field(default=None, ge=160, le=7680)
    resolution_height: int | None = Field(default=None, ge=120, le=4320)
    fps: int | None = Field(default=None, ge=1, le=120)
    process_fps: int | None = Field(default=None, ge=1, le=60)
    detection_model: str | None = Field(default=None, max_length=50)
    confidence_threshold: float | None = Field(default=None, ge=0.0, le=1.0)
    enabled_detections: list[str] | None = None
    is_active: bool | None = None
    is_recording: bool | None = None
    snapshot_interval_seconds: int | None = Field(default=None, ge=1)


class CameraResponse(CameraBase):
    id: UUID
    status: str
    last_seen_at: datetime | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# --- Detection Zone ---
class CoordinatePoint(BaseModel):
    x: float = Field(ge=0.0, le=1.0)
    y: float = Field(ge=0.0, le=1.0)


class ZoneBase(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    zone_type: str = Field(
        pattern=r"^(counting_line|intrusion|loitering|occupancy|monitoring|ppe_check)$"
    )
    coordinates: list[CoordinatePoint] = Field(min_length=2)
    direction: str | None = Field(default=None, pattern=r"^(left_to_right|top_to_bottom|both)$")
    alert_enabled: bool = True
    loitering_threshold_seconds: int = Field(default=30, ge=1)
    max_occupancy: int | None = Field(default=None, ge=1)
    target_classes: list[str] = Field(default=["person"])
    color: str = Field(default="#FF0000", pattern=r"^#[0-9A-Fa-f]{6}$")
    is_active: bool = True


class ZoneCreate(ZoneBase):
    pass


class ZoneUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    zone_type: str | None = Field(
        default=None, pattern=r"^(counting_line|intrusion|loitering|occupancy|monitoring|ppe_check)$"
    )
    coordinates: list[CoordinatePoint] | None = None
    direction: str | None = None
    alert_enabled: bool | None = None
    loitering_threshold_seconds: int | None = Field(default=None, ge=1)
    max_occupancy: int | None = None
    target_classes: list[str] | None = None
    color: str | None = Field(default=None, pattern=r"^#[0-9A-Fa-f]{6}$")
    is_active: bool | None = None


class ZoneResponse(ZoneBase):
    id: UUID
    camera_id: UUID
    created_at: datetime

    model_config = {"from_attributes": True}


# --- Event ---
class BoundingBox(BaseModel):
    x: float
    y: float
    w: float
    h: float


class EventResponse(BaseModel):
    id: UUID
    camera_id: UUID
    zone_id: UUID | None
    event_type: str
    object_class: str | None
    object_track_id: int | None
    confidence: float | None
    bounding_box: dict | None
    snapshot_path: str | None
    clip_path: str | None
    extra_metadata: dict
    severity: str
    is_acknowledged: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class EventAcknowledge(BaseModel):
    pass


# --- Alert Rule ---
class AlertRuleBase(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    camera_id: UUID
    zone_id: UUID
    event_type: str = Field(max_length=30)
    severity: str = Field(default="warning", pattern=r"^(info|warning|critical)$")
    cooldown_seconds: int = Field(default=60, ge=0)
    notification_channels: list[dict] = Field(default=[])
    schedule: dict | None = None
    is_active: bool = True


class AlertRuleCreate(AlertRuleBase):
    pass


class AlertRuleUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    event_type: str | None = Field(default=None, max_length=30)
    severity: str | None = Field(default=None, pattern=r"^(info|warning|critical)$")
    cooldown_seconds: int | None = Field(default=None, ge=0)
    notification_channels: list[dict] | None = None
    schedule: dict | None = None
    is_active: bool | None = None


class AlertRuleResponse(AlertRuleBase):
    id: UUID
    last_triggered_at: datetime | None
    created_at: datetime

    model_config = {"from_attributes": True}


# --- Notification Channel ---
class NotificationChannelBase(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    channel_type: str = Field(pattern=r"^(webhook|telegram|discord|email)$")
    config: dict
    is_active: bool = True


class NotificationChannelCreate(NotificationChannelBase):
    pass


class NotificationChannelResponse(NotificationChannelBase):
    id: UUID
    created_at: datetime

    model_config = {"from_attributes": True}


# --- Alert Log ---
class AlertLogResponse(BaseModel):
    id: UUID
    alert_rule_id: UUID | None
    event_id: UUID | None
    channel_id: UUID | None
    message: str
    status: str | None
    error_message: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


# --- Recording ---
class RecordingResponse(BaseModel):
    id: UUID
    camera_id: UUID
    file_path: str
    start_time: datetime
    end_time: datetime | None
    duration_seconds: int | None
    file_size_bytes: int | None
    format: str
    created_at: datetime

    model_config = {"from_attributes": True}


# --- Heatmap ---
class HeatmapResponse(BaseModel):
    id: UUID
    camera_id: UUID
    heatmap_type: str
    period_start: datetime
    period_end: datetime
    image_path: str
    resolution: str | None
    total_detections: int | None
    created_at: datetime

    model_config = {"from_attributes": True}


class HeatmapGenerateRequest(BaseModel):
    camera_id: UUID
    heatmap_type: str = Field(pattern=r"^(foot_traffic|vehicle_traffic|dwell_time)$")
    period_start: datetime
    period_end: datetime


# --- Health ---
class HealthResponse(BaseModel):
    status: str = "ok"
    version: str


# --- Pagination ---
class PaginationParams(BaseModel):
    skip: int = Field(default=0, ge=0)
    limit: int = Field(default=50, ge=1, le=200)
