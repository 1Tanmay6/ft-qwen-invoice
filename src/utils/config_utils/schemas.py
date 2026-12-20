from pathlib import Path

from pydantic import BaseModel


class PathsConfig(BaseModel):
    root: str
    raw: str
    bronze: str
    silver: str
    gold: str
    tmp: str
    imgs: str
    ds_name: str
    gold_train_name: str
    gold_val_name: str
    gold_test_name: str


class HFDatasetConfig(BaseModel):
    hf_repo_id: str
    json_file: str


class DataPipelineConfig(BaseModel):
    paths: PathsConfig
    hf_config: HFDatasetConfig
