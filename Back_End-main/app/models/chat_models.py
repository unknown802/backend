from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class GeoLocation(BaseModel):
    latitude: float = Field(..., description="GPS latitude of the image location")
    longitude: float = Field(..., description="GPS longitude of the image location")


class ChatRequest(BaseModel):

    # ML model outputs
    is_crack_detected: bool = Field(
        ..., description="Whether ML model detected a structural crack"
    )

    severity_score: int = Field(
        ..., ge=0, le=100, description="Severity score returned by ML model"
    )

    # User info
    user_role: str = Field(
        ..., description="User role: CIVILIAN, CIVIL_ENGINEER, ADMIN"
    )

    user_query: str = Field(
        ..., description="User's question to the AI system"
    )

    platform_context: str = Field(
        default="Web App",
        description="Platform where request originated (Mobile App or Web App)"
    )

    # Geo tag information
    location: GeoLocation

    # Optional metadata
    image_id: Optional[str] = Field(
        None, description="Unique ID of uploaded crack image"
    )

    timestamp: Optional[datetime] = Field(
        default_factory=datetime.utcnow,
        description="Time the image was captured or uploaded"
    )


class ChatResponse(BaseModel):

    response: str = Field(
        ..., description="AI generated response for the user"
    )

    severity_level: Optional[str] = Field(
        None, description="Human-readable severity classification"
    )

    risk_level: Optional[str] = Field(
        None, description="Risk category based on severity"
    )

    recommended_action: Optional[str] = Field(
        None, description="Suggested action for the crack"
    )

    location: Optional[GeoLocation] = Field(
        None, description="Geo location associated with the report"
    )

    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="Response generation time"
    )