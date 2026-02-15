from datetime import datetime, timezone
from fredapi import Fred #type: ignore

from ingestion.base.base_fetcher import BaseFetcher
from ingestion.base.fetch_policy import DataDomain
from schemas.macro import MacroIndicator
import api_keys


class FREDFetcher(BaseFetcher):

    DATASET_NAME = "macro_indicators"
    SOURCE_NAME = "fred"
    DOMAIN = DataDomain.MACRO
    SCHEMA_MODEL = MacroIndicator

    def __init__(self):
        super().__init__()
        self.client = Fred(api_keys._loaded["FRED_API_KEY"])

    # -----------------------------------------------------

    def fetch_from_source(self, entity_id, start, end):
        """
        entity_id = FRED series ID
        Example: CPIAUCSL
        """

        series = self.client.get_series(
            entity_id,
            observation_start=start.date(),
            observation_end=end.date()
        )

        records = []

        for date_index, value in series.items():

            if value is None:
                continue

            records.append({
                "indicator_id": entity_id,
                "indicator_name": entity_id,
                "country": "US",
                "date": date_index.date(),
                "value": float(value),
                "unit": None,
                "frequency": "monthly",
                "seasonal_adjustment": None,
                "data_source": "fred",
                "release_timestamp": None,
                "ingestion_timestamp": datetime.now(timezone.utc)
            })

        return records