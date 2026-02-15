from abc import ABC, abstractmethod
from typing import List, Optional, Tuple, Type, Any
from datetime import datetime

import pandas as pd
from tenacity import retry, stop_after_attempt, wait_fixed

from storage.metadata_registry import MetadataRegistryManager
from ingestion.base.fetch_policy import FETCH_POLICY, DataDomain
from ingestion.base.raw_writer import write_partitioned_parquet


class BaseFetcher(ABC):
    """
    Generic incremental ingestion engine.

    Subclasses must define:
        DATASET_NAME
        SOURCE_NAME
        DOMAIN
        SCHEMA_MODEL
        fetch_from_source()

    Time is NEVER computed internally.
    reference_time must be supplied by caller.
    """

    DATASET_NAME: str
    SOURCE_NAME: str
    DOMAIN: DataDomain
    SCHEMA_MODEL: Type

    # -----------------------------------------------------
    # INIT
    # -----------------------------------------------------

    def __init__(self):
        self.registry = MetadataRegistryManager()

    # -----------------------------------------------------
    # PUBLIC EXECUTION ENTRY
    # -----------------------------------------------------

    def run(
        self,
        entity_id: str,
        reference_time: datetime
    ) -> None:
        """
        Execute incremental ingestion for one entity.

        Parameters
        ----------
        entity_id : str
            Symbol / indicator / identifier

        reference_time : datetime (UTC REQUIRED)
            External clock provided by caller.
        """

        if reference_time is None:
            raise ValueError("reference_time must be provided explicitly")

        # -----------------------------
        # lookup last stored timestamp
        # -----------------------------

        last_ts = self.registry.get_last_available_timestamp(
            dataset_name=self.DATASET_NAME,
            source_name=self.SOURCE_NAME,
            entity_id=entity_id
        )

        # -----------------------------
        # compute fetch window
        # -----------------------------

        window_fn = FETCH_POLICY[self.DOMAIN]
        start, end = window_fn(last_ts, reference_time)

        if start is None or end is None:
            print("Already up to date. Nothing to fetch.")
            return

        if start > end:
            print("Invalid fetch window. Skipping.")
            return

        print(f"Fetch window: {start} → {end}")

        # -----------------------------
        # fetch raw data
        # -----------------------------

        raw_records = self.fetch_from_source(
            entity_id=entity_id,
            start=start,
            end=end
        )

        if not raw_records:
            print("No records returned from source.")
            return

        # -----------------------------
        # validate schema
        # -----------------------------

        validated_records = self._validate_records(raw_records)

        if not validated_records:
            print("No valid records after schema validation.")
            return

        # -----------------------------
        # convert to dataframe
        # -----------------------------

        df = pd.DataFrame(
            [record.model_dump() for record in validated_records]
        )

        # -----------------------------
        # write raw storage
        # -----------------------------

        write_partitioned_parquet(
            df=df,
            dataset=self.DATASET_NAME,
            source=self.SOURCE_NAME,
            entity=entity_id
        )

        # -----------------------------
        # determine latest timestamp
        # -----------------------------

        newest_ts = self._extract_latest_timestamp(validated_records)

        # -----------------------------
        # update registry
        # -----------------------------

        self.registry.update_after_fetch(
            dataset_name=self.DATASET_NAME,
            source_name=self.SOURCE_NAME,
            entity_id=entity_id,
            last_available_timestamp=newest_ts,
            records_added=len(validated_records),
            fetch_status="success",
            schema_version="v1"
        )

        print(f"Ingested {len(validated_records)} records.")

    # -----------------------------------------------------
    # VALIDATION
    # -----------------------------------------------------

    def _validate_records(self, raw_data: List[dict]):
        validated = []
        for row in raw_data:
            validated.append(self.SCHEMA_MODEL(**row))
        return validated

    # -----------------------------------------------------
    # TIMESTAMP EXTRACTION (GENERIC)
    # -----------------------------------------------------

    def _extract_latest_timestamp(self, records: List[Any]) -> Optional[datetime]:
        """
        Detect which timestamp field exists and return max.
        """

        if not records:
            return None

        candidate_fields = [
            "datetime",
            "published_timestamp",
            "date",
            "release_timestamp"
        ]

        for field in candidate_fields:
            if hasattr(records[0], field):
                values = [
                    getattr(r, field)
                    for r in records
                    if getattr(r, field) is not None
                ]
                return max(values) if values else None

        raise RuntimeError("No timestamp field found in schema")

    # -----------------------------------------------------
    # SOURCE FETCH (IMPLEMENT IN CHILD)
    # -----------------------------------------------------

    @abstractmethod
    @retry(stop=stop_after_attempt(3), wait=wait_fixed(2))
    def fetch_from_source(
        self,
        entity_id: str,
        start: datetime,
        end: datetime
    ) -> List[dict]:
        """
        Must return list of dictionaries compatible with SCHEMA_MODEL.
        """
        pass