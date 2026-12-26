"""Structured output format and validation."""

from datetime import datetime, timezone
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field

MAX_COMPLAINT_LENGTH = 2000


class Category(str, Enum):
    ELECTRICAL = "Electrical"
    MECHANICAL = "Mechanical"
    SENSOR = "Sensor"
    UNKNOWN = "Unknown"


class Priority(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


class Classification(BaseModel):
    """What the classifier must return. Any value outside the enums is rejected."""

    category: Category
    priority: Priority
    explanation: str = Field(min_length=1)


class ComplaintInput(BaseModel):
    """Validates the user's text before it is sent to the classifier."""

    model_config = ConfigDict(str_strip_whitespace=True)

    complaint: str = Field(min_length=3, max_length=MAX_COMPLAINT_LENGTH)


class ComplaintRecord(BaseModel):
    """The final result: returned as JSON and stored in the database."""

    id: int | None = None  # Assigned by the database on insert
    complaint: str
    category: Category
    priority: Priority
    explanation: str
    classified_by: str  # "llm" or "rules"
    created_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(timespec="seconds")
    )
