from pathlib import Path

from utils.logging_utils import get_logger

from .truncate_json_annotation import (
    check_for_samples,
    remove_unnecessary_keys,
    save_to_jsonl,
)

logger = get_logger(__name__)


def run_bronze_layer(
    inp_path: Path, repo_id: str, filename: str, output_path: Path, output_filename: str
):
    logger.debug(
        "Starting bronze layer",
        extra={
            "inp_path": str(inp_path),
            "repo_id": repo_id,
            "filename": filename,
            "output_path": str(output_path),
            "output_filename": output_filename,
        },
    )

    if check_for_samples(path=inp_path, repo_id=repo_id, filename=filename):
        logger.info("Completed dataset checking", extra={"stage": "bronze_check"})
    else:
        logger.error("Cannot load the raw dataset", extra={"stage": "bronze_check"})
        raise Exception("Cannot Load the Raw Dataset")

    ds = remove_unnecessary_keys(path=inp_path, filename=filename)
    logger.info(
        "Truncated the original JSON",
        extra={"stage": "bronze_truncate", "valid_rows": len(ds)},
    )
    if save_to_jsonl(ds=ds, path=output_path, filename=output_filename):
        logger.info(
            "Saved bronze dataset",
            extra={
                "stage": "bronze_save",
                "output_path": str(output_path),
                "output_filename": output_filename,
                "rows": len(ds),
            },
        )
    else:
        logger.error("Failed to save the bronze JSONL", extra={"stage": "bronze_save"})
        raise Exception("Failed to save the Bronze JSONL")


__all__ = [run_bronze_layer]
