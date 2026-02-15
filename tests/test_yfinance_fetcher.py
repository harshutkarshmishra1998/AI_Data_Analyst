from datetime import datetime, timezone
from ingestion.market.yfinance_fetcher import YahooFinanceFetcher


def main():

    fetcher = YahooFinanceFetcher()

    simulated_time = datetime(2026, 2, 10, tzinfo=timezone.utc) # Fetch data from 1 year before this date 2024-02-10 → 2025-02-09)

    fetcher.run(
        entity_id="RELIANCE.NS",
        reference_time=simulated_time
    )


if __name__ == "__main__":
    main()