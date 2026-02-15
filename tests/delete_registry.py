# from storage.metadata_registry import MetadataRegistryManager

# registry = MetadataRegistryManager()

# registry.delete_entry(
#     dataset_name="market_prices",
#     source_name="yfinance",
#     entity_id="RELIANCE.NS"
# )

# print("Registry entry removed.")

from storage.metadata_registry import MetadataRegistryManager

registry = MetadataRegistryManager()

registry.delete_entry(
    dataset_name="news_events",
    source_name="newsapi",
    entity_id="stock market"
)