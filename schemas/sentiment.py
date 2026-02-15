from datetime import datetime
from pydantic import field_validator
from .base import SchemaBase, ensure_utc


class NewsSentiment(SchemaBase):
    news_id: str

    sentiment_label: str
    sentiment_score: float

    positive_prob: float
    neutral_prob: float
    negative_prob: float

    model_name: str
    model_version: str
    inference_timestamp: datetime

    @field_validator("inference_timestamp")
    @classmethod
    def validate_inference_timestamp(cls, v: datetime):
        return ensure_utc(v)