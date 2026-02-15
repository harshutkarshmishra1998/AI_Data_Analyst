import yfinance as yf #type: ignore
import pandas as pd
from datetime import datetime, timezone, timedelta
import contextlib
import io

from ingestion.base.base_fetcher import BaseFetcher
from ingestion.base.fetch_policy import DataDomain
from schemas.market import MarketPrice


class YahooFinanceFetcher(BaseFetcher):

    DATASET_NAME = "market_prices"
    SOURCE_NAME = "yfinance"
    DOMAIN = DataDomain.MARKET
    SCHEMA_MODEL = MarketPrice

    # -----------------------------------------------------

    def fetch_from_source(self, entity_id, start, end):

        # suppress noisy yahoo prints
        with contextlib.redirect_stdout(io.StringIO()):
            data = yf.download(
                entity_id,
                start=start.date(),
                end=(end + timedelta(days=1)).date(),
                progress=False,
                auto_adjust=False,
                group_by="column"
            )

        if data.empty:
            print("No trading data available in requested window.")
            return []

        # -------------------------------------------------
        # FIX MULTIINDEX COLUMN STRUCTURE
        # -------------------------------------------------

        if isinstance(data.columns, pd.MultiIndex):
            data.columns = data.columns.get_level_values(0)

        data = data.reset_index()

        # -------------------------------------------------
        # BUILD RECORDS
        # -------------------------------------------------

        records = []

        for _, row in data.iterrows():

            # skip rows with missing price
            if pd.isna(row["Close"]):
                continue

            records.append({
                "symbol": entity_id,
                "exchange": "NSE",
                "asset_type": "equity",
                "datetime": datetime(
                    row["Date"].year,
                    row["Date"].month,
                    row["Date"].day,
                    tzinfo=timezone.utc
                ),
                "open": float(row["Open"]),
                "high": float(row["High"]),
                "low": float(row["Low"]),
                "close": float(row["Close"]),
                "adjusted_close": float(row.get("Adj Close", row["Close"])),
                "volume": float(row.get("Volume", 0.0)),
                "currency": "INR",
                "data_source": "yfinance",
                "ingestion_timestamp": datetime.now(timezone.utc)
            })

        return records