from datetime import datetime
from typing import Optional
from pydantic import field_validator
from .base import SchemaBase, ensure_utc


class IngestionMetadata(SchemaBase):
    dataset_name: str
    source_name: str
    entity_id: str

    last_available_timestamp: Optional[datetime] = None
    last_fetch_timestamp: Optional[datetime] = None

    fetch_status: str
    records_added: int

    schema_version: str
    checksum: Optional[str] = None

    @field_validator("last_available_timestamp", "last_fetch_timestamp")
    @classmethod
    def validate_optional_timestamps(cls, v):
        if v is None:
            return v
        return ensure_utc(v)