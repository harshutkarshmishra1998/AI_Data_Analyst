from datetime import datetime as dt
from typing import Optional
from pydantic import field_validator
from .base import TimestampedRecord, ensure_utc


class MarketPrice(TimestampedRecord):
    symbol: str
    exchange: str
    asset_type: str
    datetime: dt

    open: float
    high: float
    low: float
    close: float

    adjusted_close: Optional[float] = None
    volume: Optional[float] = None

    currency: str
    data_source: str

    dividend: Optional[float] = None
    split_ratio: Optional[float] = None
    vwap: Optional[float] = None
    open_interest: Optional[float] = None

    @field_validator("datetime")
    @classmethod
    def validate_market_datetime(cls, v: dt):
        return ensure_utc(v)