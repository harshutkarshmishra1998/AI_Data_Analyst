from datetime import datetime, timezone
from ingestion.macro.fred_fetcher import FREDFetcher


def main():

    fetcher = FREDFetcher()

    reference_time = datetime(2026, 2, 10, tzinfo=timezone.utc)

    fetcher.run(
        entity_id="CPIAUCSL",
        reference_time=reference_time
    )


if __name__ == "__main__":
    main()