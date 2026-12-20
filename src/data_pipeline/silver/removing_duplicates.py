import re

import pandas as pd

from utils.logging_utils import get_logger

logger = get_logger(__name__)


def drop_duplicates(bronze_df: pd.DataFrame) -> pd.DataFrame:
    try:
        initial_rows = len(bronze_df)
        logger.debug("Removing duplicate OCR rows", extra={"rows": initial_rows})
        val_counts = bronze_df["ocr_text"].value_counts(ascending=False).reset_index()
        duplicates = val_counts[val_counts["count"] > 1]["ocr_text"]
        to_be_removed = []
        for x in duplicates:
            dup_set = bronze_df[bronze_df["ocr_text"] == x]
            to_be_removed.append(dup_set.index.to_list()[0])
        bronze_df = bronze_df.drop(to_be_removed)
        bronze_df.reset_index(drop=True)
        logger.debug(
            "Duplicate removal complete",
            extra={
                "duplicate_groups": len(duplicates),
                "removed_rows": len(to_be_removed),
                "remaining_rows": len(bronze_df),
            },
        )
        return bronze_df
    except Exception as e:
        logger.exception(
            "Failed to remove duplicates",
            extra={"rows": len(bronze_df) if "bronze_df" in locals() else None},
        )
        raise Exception(e)


def sort_records(df: pd.DataFrame) -> pd.DataFrame:
    try:
        logger.debug("Sorting records by invoice file index", extra={"rows": len(df)})
        pattern = r".*-(\d*).jpg"
        df = df.sort_values(
            by="filepath",
            key=lambda col: col.str.extract(pattern, expand=False).astype(int),
        )
        logger.debug("Record sorting complete")
        return df
    except Exception as e:
        logger.exception("Failed to sort records")
        raise Exception(e)
