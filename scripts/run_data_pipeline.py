from pathlib import Path
from src.utils import encode_timestamp, load_validated_config
from src.utils.config_utils.schemas import DataPipelineConfig
from src.data_pipeline.bronze import run_bronze_layer
from src.data_pipeline.silver import run_silver_layer
from src.data_pipeline.gold import run_gold_layer


def setup_data_folders(
        with_hash_key: bool = True,
        config_path: Path = Path('./config/data_pipeline.yaml')
) -> DataPipelineConfig:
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
            dir = Path(dir)
            if with_hash_key:
                versioned_dir = dir.with_name(
                    f"{dir.name}_{encoded_time_st}")
            else:
                versioned_dir = dir.with_name(
                    f"{dir.name}")
            versioned_dir.mkdir(parents=True, exist_ok=True)
        tmp_dir = Path(tmp_dir)
        tmp_dir.mkdir(parents=True, exist_ok=True)
        return cfg
    except FileNotFoundError as fnfe:
        raise FileNotFoundError(fnfe)
    except Exception as e:
        raise Exception(e)


def run_data_pipeline(with_hash_key: bool = False,
                      config_path: Path = Path('./config/data_pipeline.yaml')
                      ) -> dict[str, str]:
    cfg = setup_data_folders(
        with_hash_key=with_hash_key, config_path=config_path)

    run_bronze_layer(
        inp_path=cfg.paths.raw,
        repo_id=cfg.hf_config.hf_repo_id,
        filename=cfg.hf_config.json_file,
        output_path=cfg.paths.bronze,
        output_filename=cfg.paths.ds_name
    )
    run_silver_layer(
        inp_filename=cfg.paths.ds_name,
        inp_path=cfg.paths.bronze,
        output_filename=cfg.paths.ds_name,
        output_path=cfg.paths.silver
    )
    run_gold_layer(
        inp_filename=cfg.paths.ds_name,
        inp_path=cfg.paths.silver,
        output_path=cfg.paths.gold,
        train_output_filename=cfg.paths.gold_train_name,
        val_output_filename=cfg.paths.gold_val_name,
        test_output_filename=cfg.paths.gold_test_name
    )
