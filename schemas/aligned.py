from datetime import date
from typing import Dict, Any, Optional
from .base import SchemaBase


class MarketAlignedDaily(SchemaBase):
    date: date
    symbol: str

    close: float
    return_1d: Optional[float] = None
    volatility_20d: Optional[float] = None

    macro_features: Dict[str, float] = {}
    sentiment_score: Optional[float] = None

    regime_label: Optional[str] = None
    data_completeness: Optional[float] = None