import json
from pathlib import Path

import pandas as pd

from .logging_utils import get_logger

logger = get_logger(__name__)


def load_json(path: Path, filename: str) -> list[dict]:
    filepath = path / Path(filename)
    try:
        logger.debug("Loading JSON file", extra={"filepath": str(filepath)})
        complete_dataset = json.loads(filepath.read_text())
        logger.debug(
            "Loaded JSON file",
            extra={"filepath": str(filepath), "samples": len(complete_dataset.get("samples", [])) if isinstance(complete_dataset, dict) else None},
        )
        return complete_dataset
    except Exception as e:
        logger.exception("Failed to load JSON file", extra={"filepath": str(filepath)})
        raise Exception(e)


def save_to_jsonl(ds: list[dict], path: Path, filename: str) -> bool:
    output_filepath = path / Path(filename)
    try:
        logger.debug(
            "Saving JSONL file",
            extra={"filepath": str(output_filepath), "rows": len(ds)},
        )
        with open(str(output_filepath), "w") as f:
            for data_point in ds:
                f.write(json.dumps(data_point) + "\n")
        logger.info(
            "Saved JSONL file",
            extra={"filepath": str(output_filepath), "rows": len(ds)},
        )
        return True
    except Exception as e:
        logger.exception(
            "Failed to save JSONL file", extra={"filepath": str(output_filepath)}
        )
        raise Exception(e)


def load_to_df(path: Path, filename: str, lines: bool = False) -> pd.DataFrame:
    filepath = path / Path(filename)
    try:
        logger.debug(
            "Loading dataframe",
            extra={"filepath": filepath.as_posix(), "lines": lines},
        )
        df = pd.read_json(filepath.as_posix(), lines=lines)
        logger.debug(
            "Loaded dataframe",
            extra={
                "filepath": filepath.as_posix(),
                "rows": len(df),
                "columns": list(df.columns),
            },
        )
        return df
    except Exception as e:
        logger.exception(
            "Failed to load dataframe",
            extra={"filepath": filepath.as_posix(), "lines": lines},
        )
        raise Exception(e)


def save_df_to_jsonl(path: Path, filename: str, df: pd.DataFrame) -> bool:
    output_filepath = path / Path(filename)
    try:
        logger.debug(
            "Saving dataframe to JSONL",
            extra={"filepath": str(output_filepath), "rows": len(df)},
        )
        with open(str(output_filepath), "w") as f:
            for data_point in df.to_dict(orient="records"):
                f.write(json.dumps(data_point) + "\n")
        logger.info(
            "Saved dataframe to JSONL",
            extra={"filepath": str(output_filepath), "rows": len(df)},
        )
        return True
    except Exception as e:
        logger.exception(
            "Failed to save dataframe to JSONL",
            extra={"filepath": str(output_filepath)},
        )
        raise Exception(e)
