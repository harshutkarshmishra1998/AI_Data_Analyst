from datetime import datetime, timezone, timedelta
from newsapi import NewsApiClient #type: ignore
import os
from dotenv import load_dotenv

from ingestion.base.base_fetcher import BaseFetcher
from ingestion.base.fetch_policy import DataDomain
from schemas.news import NewsEvent


import api_keys


def _format_newsapi_datetime(dt: datetime) -> str:
    return dt.replace(tzinfo=None).strftime("%Y-%m-%dT%H:%M:%S")


class NewsAPIFetcher(BaseFetcher):

    DATASET_NAME = "news_events"
    SOURCE_NAME = "newsapi"
    DOMAIN = DataDomain.NEWS
    SCHEMA_MODEL = NewsEvent

    def __init__(self):
        super().__init__()
        self.client = NewsApiClient(api_key=api_keys._loaded["NEWS_API_KEY"])

    # -----------------------------------------------------

    def fetch_from_source(self, entity_id, start, end):

        # -------------------------------------------------
        # NEWSAPI FREE PLAN LIMIT (30 days from REAL NOW)
        # -------------------------------------------------

        real_now = datetime.now(timezone.utc)
        provider_limit = real_now - timedelta(days=30)

        if start < provider_limit:
            print("Adjusting start date to NewsAPI 30-day limit.")
            start = provider_limit

        if start >= end:
            print("No valid news window after provider limit.")
            return []

        # -------------------------------------------------

        response = self.client.get_everything(
            q=entity_id,
            from_param=_format_newsapi_datetime(start),
            to=_format_newsapi_datetime(end),
            language="en",
            sort_by="publishedAt",
            page_size=100
        )

        articles = response.get("articles", [])

        records = []

        for i, article in enumerate(articles):

            published = article.get("publishedAt")
            if not published:
                continue

            published_dt = datetime.fromisoformat(
                published.replace("Z", "+00:00")
            )

            records.append({
                "news_id": f"{entity_id}_{i}_{published}",
                "published_timestamp": published_dt,
                "source": article.get("source", {}).get("name", "unknown"),
                "title": article.get("title"),
                "description": article.get("description"),
                "full_text": article.get("content"),
                "url": article.get("url"),
                "language": "en",
                "region": None,
                "event_type": "market_news",
                "related_symbols": [],
                "relevance_score": None,
                "data_source": "newsapi",
                "ingestion_timestamp": datetime.now(timezone.utc)
            })

        return records