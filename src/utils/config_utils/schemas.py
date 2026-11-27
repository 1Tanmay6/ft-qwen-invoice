from pathlib import Path
from pydantic import BaseModel


class PathsConfig(BaseModel):
    root: Path
    bronze: str
    silver: str
    gold: str
    tmp: str
    imgs: str
    ds_name: str


class HFDatasetConfig(BaseModel):
    hf_repo_id: str
    json_file: str


class DataPipelineConfig(BaseModel):
    paths: PathsConfig
    hf_config: HFDatasetConfig
