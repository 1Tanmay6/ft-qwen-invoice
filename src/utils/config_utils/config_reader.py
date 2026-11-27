from pathlib import Path
from typing import Any, Type, TypeVar
import yaml
from pydantic import BaseModel, Field

T = TypeVar("T", bound=BaseModel)


def read_raw_yaml(file_path: str | Path) -> dict[str, Any]:
    """Safely read a YAML file and return a standard Python dictionary."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Configuration file not found: {path}")

    with path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    # Return empty dict if the YAML file is completely blank
    return data or {}


def load_validated_config(file_path: str | Path, schema: Type[T]) -> T:
    """Read a YAML file and validate its structure against a Pydantic model."""
    raw_data = read_raw_yaml(file_path)
    return schema.model_validate(raw_data)


if __name__ == "__main__":
    from .schemas import DataPipelineConfig
    # Option A: Quick dictionary lookup (no schema required)
    # raw_cfg = read_raw_yaml("config/pipeline.yaml")
    # print("Raw dict:", raw_cfg)

    # Option B: Strictly validated config object with IDE autocomplete
    cfg = load_validated_config(
        "config/data_pipeline.yaml", DataPipelineConfig)
    print(
        f"Running dataset {cfg.paths}")
