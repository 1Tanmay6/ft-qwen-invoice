import time
from pathlib import Path

from utils.loading_saving import load_to_df, save_df_to_jsonl
from utils.logging_utils import get_logger

from .split_store import random_shuffle, split

logger = get_logger(__name__)


def run_gold_layer(
    inp_path: Path,
    inp_filename: str,
    output_path: Path,
    train_output_filename: str,
    val_output_filename: str,
    test_output_filename: str,
):
    logger.debug(
        "Starting gold layer",
        extra={
            "inp_path": str(inp_path),
            "inp_filename": inp_filename,
            "output_path": str(output_path),
            "train_output_filename": train_output_filename,
            "val_output_filename": val_output_filename,
            "test_output_filename": test_output_filename,
        },
    )
    start_time = time.perf_counter()
    silver_df = load_to_df(path=inp_path, filename=inp_filename, lines=True)
    logger.debug("Loaded silver dataframe", extra={"rows": len(silver_df)})

    df = random_shuffle(silver_df=silver_df)
    train_df, val_df, test_df = split(gold_df=df)

    save_df_to_jsonl(path=output_path, filename=train_output_filename, df=train_df)
    save_df_to_jsonl(path=output_path, filename=val_output_filename, df=val_df)
    save_df_to_jsonl(path=output_path, filename=test_output_filename, df=test_df)

    logger.info(
        "Saved gold dataset splits",
        extra={
            "stage": "gold_save",
            "output_path": str(output_path),
            "train_rows": len(train_df),
            "val_rows": len(val_df),
            "test_rows": len(test_df),
            "duration_seconds": round(time.perf_counter() - start_time, 3),
        },
    )


__all__ = [run_gold_layer]
