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


class ModelParamsConfig(BaseModel):
    model: str
    max_sequence_length: int
    num_beams: int
    do_sample: bool
    thinking: bool
    output_type: str


class DataConfig(BaseModel):
    test: str
    val: str
    train: str


class InferenceConfig(BaseModel):
    params: ModelParamsConfig
    system_prompt: str
    data: DataConfig


class FineTuneConfig(BaseModel):
    system_prompt: str
    data: DataConfig
