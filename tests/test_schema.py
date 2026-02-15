from schemas import MarketPrice
from datetime import datetime

record = MarketPrice(
    symbol="RELIANCE.NS",
    exchange="NSE",
    asset_type="equity",
    datetime=datetime.utcnow(),
    open=2500.0,
    high=2550.0,
    low=2480.0,
    close=2525.0,
    currency="INR",
    data_source="yfinance",
    ingestion_timestamp=datetime.utcnow()
)

print(record.model_dump())