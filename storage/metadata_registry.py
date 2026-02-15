from pathlib import Path
from datetime import datetime, timezone
from typing import Optional, List

import pandas as pd

from schemas.ingestion_metadata import IngestionMetadata


# =========================================================
# CONFIG
# =========================================================

REGISTRY_PATH = Path("data/metadata/ingestion_registry.parquet")
REGISTRY_PATH.parent.mkdir(parents=True, exist_ok=True)


# =========================================================
# HELPER
# =========================================================

def utc_now() -> datetime:
    return datetime.now(timezone.utc)


# =========================================================
# METADATA REGISTRY MANAGER
# =========================================================

class MetadataRegistryManager:
    """
    Persistent ingestion metadata store.

    Backed by Parquet.
    Ensures one row per (dataset, source, entity).
    """

    def __init__(self, path: Path = REGISTRY_PATH):
        self.path = path
        self._df = self._load_or_initialize()

    # -----------------------------------------------------
    # INTERNAL LOAD / SAVE
    # -----------------------------------------------------

    def _load_or_initialize(self) -> pd.DataFrame:
        if self.path.exists():
            return pd.read_parquet(self.path)

        # initialize empty registry
        df = pd.DataFrame(columns=[
            "dataset_name",
            "source_name",
            "entity_id",
            "last_available_timestamp",
            "last_fetch_timestamp",
            "fetch_status",
            "records_added",
            "schema_version",
            "checksum"
        ])

        self._save(df)
        return df

    def _save(self, df: pd.DataFrame):
        df.to_parquet(self.path, index=False)

    # -----------------------------------------------------
    # QUERY METHODS
    # -----------------------------------------------------

    def get_entry(
        self,
        dataset_name: str,
        source_name: str,
        entity_id: str
    ) -> Optional[IngestionMetadata]:

        mask = (
            (self._df["dataset_name"] == dataset_name) &
            (self._df["source_name"] == source_name) &
            (self._df["entity_id"] == entity_id)
        )

        rows = self._df[mask]

        if rows.empty:
            return None

        return IngestionMetadata(**rows.iloc[0].to_dict())

    def get_last_available_timestamp(
        self,
        dataset_name: str,
        source_name: str,
        entity_id: str
    ) -> Optional[datetime]:

        entry = self.get_entry(dataset_name, source_name, entity_id)
        return entry.last_available_timestamp if entry else None

    def list_entities(
        self,
        dataset_name: Optional[str] = None,
        source_name: Optional[str] = None
    ) -> List[str]:

        df = self._df

        if dataset_name:
            df = df[df["dataset_name"] == dataset_name]

        if source_name:
            df = df[df["source_name"] == source_name]

        return df["entity_id"].unique().tolist()

    # -----------------------------------------------------
    # UPSERT (CREATE OR UPDATE)
    # -----------------------------------------------------

    def upsert(self, record: IngestionMetadata):
        """
        Insert new entry OR update existing.
        """

        record_dict = record.model_dump()

        key_mask = (
            (self._df["dataset_name"] == record.dataset_name) &
            (self._df["source_name"] == record.source_name) &
            (self._df["entity_id"] == record.entity_id)
        )

        if key_mask.any():
            # update existing row
            idx = self._df[key_mask].index[0]
            for col, val in record_dict.items():
                self._df.at[idx, col] = val
        else:
            # append new row
            self._df = pd.concat(
                [self._df, pd.DataFrame([record_dict])],
                ignore_index=True
            )

        self._save(self._df)

    # -----------------------------------------------------
    # UPDATE AFTER FETCH
    # -----------------------------------------------------

    def update_after_fetch(
        self,
        dataset_name: str,
        source_name: str,
        entity_id: str,
        last_available_timestamp: Optional[datetime],
        records_added: int,
        fetch_status: str,
        schema_version: str,
        checksum: Optional[str] = None
    ):
        """
        Standard ingestion update method.
        """

        record = IngestionMetadata(
            dataset_name=dataset_name,
            source_name=source_name,
            entity_id=entity_id,
            last_available_timestamp=last_available_timestamp,
            last_fetch_timestamp=utc_now(),
            fetch_status=fetch_status,
            records_added=records_added,
            schema_version=schema_version,
            checksum=checksum
        )

        self.upsert(record)

    # -----------------------------------------------------
    # DELETE ENTRY
    # -----------------------------------------------------

    def delete_entry(
        self,
        dataset_name: str,
        source_name: str,
        entity_id: str
    ):
        mask = ~(
            (self._df["dataset_name"] == dataset_name) &
            (self._df["source_name"] == source_name) &
            (self._df["entity_id"] == entity_id)
        )

        self._df = self._df[mask]
        self._save(self._df)

    # -----------------------------------------------------
    # FULL REGISTRY VIEW
    # -----------------------------------------------------

    def to_dataframe(self) -> pd.DataFrame:
        return self._df.copy()