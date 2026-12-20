from pathlib import Path
from typing import Any, Type, TypeVar

import yaml
from pydantic import BaseModel, Field

from ..logging_utils import get_logger

logger = get_logger(__name__)

T = TypeVar("T", bound=BaseModel)


def read_raw_yaml(file_path: str | Path) -> dict[str, Any]:
    """Safely read a YAML file and return a standard Python dictionary."""
    path = Path(file_path)
    logger.debug("Reading raw YAML file", extra={"file_path": str(path)})
    if not path.exists():
        logger.error("Configuration file not found", extra={"file_path": str(path)})
        raise FileNotFoundError(f"Configuration file not found: {path}")

    with path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    # Return empty dict if the YAML file is completely blank
    result = data or {}
    logger.debug(
        "Read raw YAML file",
        extra={"file_path": str(path), "top_level_keys": list(result.keys())},
    )
    return result


def load_validated_config(file_path: str | Path, schema: Type[T]) -> T:
    """Read a YAML file and validate its structure against a Pydantic model."""
    logger.debug(
        "Loading and validating config",
        extra={"file_path": str(file_path), "schema": schema.__name__},
    )
    raw_data = read_raw_yaml(file_path)
    try:
        validated = schema.model_validate(raw_data)
    except Exception as e:
        logger.exception(
            "Configuration validation failed",
            extra={"file_path": str(file_path), "schema": schema.__name__},
        )
        raise Exception(e)
    logger.info(
        "Configuration validated",
        extra={"file_path": str(file_path), "schema": schema.__name__},
    )
    return validated


if __name__ == "__main__":
    from .schemas import DataPipelineConfig
    # Option A: Quick dictionary lookup (no schema required)
    # raw_cfg = read_raw_yaml("config/pipeline.yaml")
    # print("Raw dict:", raw_cfg)

    # Option B: Strictly validated config object with IDE autocomplete
    cfg = load_validated_config("config/data_pipeline.yaml", DataPipelineConfig)
    logger.info("Running dataset", extra={"paths": cfg.paths.model_dump()})
