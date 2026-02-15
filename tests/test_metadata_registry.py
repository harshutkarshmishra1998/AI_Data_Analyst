from datetime import datetime, timezone
from storage.metadata_registry import MetadataRegistryManager

registry = MetadataRegistryManager()

registry.update_after_fetch(
    dataset_name="market_prices",
    source_name="yfinance",
    entity_id="RELIANCE.NS",
    last_available_timestamp=datetime(2026, 2, 15, tzinfo=timezone.utc),
    records_added=1,
    fetch_status="success",
    schema_version="v1"
)

print(registry.to_dataframe())