from datetime import datetime
from typing import List, Optional
from pydantic import field_validator
from .base import TimestampedRecord, ensure_utc


class NewsEvent(TimestampedRecord):
    news_id: str
    published_timestamp: datetime

    source: str
    title: str
    description: Optional[str] = None
    full_text: Optional[str] = None

    url: str
    language: Optional[str] = None
    region: Optional[str] = None

    event_type: Optional[str] = None
    related_symbols: List[str] = []

    relevance_score: Optional[float] = None
    data_source: str

    @field_validator("published_timestamp")
    @classmethod
    def validate_published_timestamp(cls, v: datetime):
        return ensure_utc(v)