from datetime import datetime, timezone
from pydantic import BaseModel, ConfigDict, field_validator


def ensure_utc(dt: datetime) -> datetime:
    """
    Convert any datetime to UTC.
    If timezone-naive, assume UTC.
    """
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


class SchemaBase(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        validate_assignment=True,
        arbitrary_types_allowed=True
    )


class TimestampedRecord(SchemaBase):
    ingestion_timestamp: datetime

    @field_validator("ingestion_timestamp")
    @classmethod
    def validate_ingestion_timestamp(cls, v: datetime):
        return ensure_utc(v)