from datetime import datetime, timezone
from ingestion.news.newsapi_fetcher import NewsAPIFetcher


def main():

    fetcher = NewsAPIFetcher()

    # reference_time = datetime(2026, 2, 10, tzinfo=timezone.utc)
    reference_time = datetime.now(timezone.utc)

    fetcher.run(
        entity_id="stock market",
        reference_time=reference_time
    )


if __name__ == "__main__":
    main()