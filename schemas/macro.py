from datetime import datetime, date
from typing import Optional
from pydantic import field_validator
from .base import TimestampedRecord, ensure_utc


class MacroIndicator(TimestampedRecord):
    indicator_id: str
    indicator_name: str
    country: str

    date: date
    value: float

    unit: Optional[str] = None
    frequency: str
    seasonal_adjustment: Optional[str] = None

    data_source: str
    release_timestamp: Optional[datetime] = None

    @field_validator("release_timestamp")
    @classmethod
    def validate_release_timestamp(cls, v):
        if v is None:
            return v
        return ensure_utc(v)