import time
from pathlib import Path

from utils.loading_saving import load_to_df, save_df_to_jsonl
from utils.logging_utils import get_logger

from .removing_duplicates import drop_duplicates, sort_records

logger = get_logger(__name__)


def run_silver_layer(
    inp_path: Path, inp_filename: str, output_path: Path, output_filename: str
):
    logger.debug(
        "Starting silver layer",
        extra={
            "inp_path": str(inp_path),
            "inp_filename": inp_filename,
            "output_path": str(output_path),
            "output_filename": output_filename,
        },
    )
    start_time = time.perf_counter()
    bronze_df = load_to_df(path=inp_path, filename=inp_filename, lines=True)
    logger.debug("Loaded bronze dataframe", extra={"rows": len(bronze_df)})

    silver_df = drop_duplicates(bronze_df=bronze_df)
    logger.debug("Dropped duplicates", extra={"rows": len(silver_df)})
    silver_df = sort_records(df=silver_df)

    if save_df_to_jsonl(path=output_path, filename=output_filename, df=silver_df):
        logger.info(
            "Saved silver dataset",
            extra={
                "stage": "silver_save",
                "output_path": str(output_path),
                "output_filename": output_filename,
                "rows": len(silver_df),
                "duration_seconds": round(time.perf_counter() - start_time, 3),
            },
        )
    else:
        logger.error("Failed to save the silver JSONL", extra={"stage": "silver_save"})
        raise Exception("Failed to save the Silver JSONL")


__all__ = [run_silver_layer]
