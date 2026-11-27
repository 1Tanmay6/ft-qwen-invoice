from pathlib import Path
from ..utils import encode_timestamp, load_validated_config
from ..utils.config_utils.schemas import DataPipelineConfig


def setup_data_folders(
        with_hash_key: bool = True,
        config_path: Path = Path('./config/data_pipeline.yaml')
) -> bool:
    try:
        if not config_path.exists():
            raise FileNotFoundError(
                f"Required file not found: {config_path.resolve()}")
        else:
            cfg = load_validated_config(
                file_path=config_path, schema=DataPipelineConfig)

        encoded_time_st = encode_timestamp() if with_hash_key else ""

        dirs = (cfg.paths.bronze, cfg.paths.silver, cfg.paths.gold)
        tmp_dir = cfg.paths.tmp
        for dir in dirs:
            versioned_dir = dir.with_name(
                f"{dir.name}_{encoded_time_st}")
            versioned_dir.mkdir(parents=True, exist_ok=True)
        tmp_dir.mkdir(parents=True, exist_ok=True)
        return True
    except FileNotFoundError as fnfe:
        raise FileNotFoundError(fnfe)
    except Exception as e:
        raise Exception(e)
