import argparse
import time
from pathlib import Path

from data_pipeline.bronze import run_bronze_layer
from data_pipeline.gold import run_gold_layer
from data_pipeline.silver import run_silver_layer
from utils import encode_timestamp, load_validated_config
from utils.config_utils.schemas import DataPipelineConfig
from utils.logging_utils import (
    configure_logging,
    get_logger,
    log_context,
)

logger = get_logger(__name__)


def setup_data_folders(
    with_hash_key: bool = True, config_path: Path = Path("./config/data_pipeline.yaml")
) -> DataPipelineConfig:
    logger.debug(
        "Setting up data folders",
        extra={"config_path": str(config_path), "with_hash_key": with_hash_key},
    )
    try:
        if not config_path.exists():
            logger.error(
                "Configuration file not found",
                extra={"config_path": str(config_path.resolve())},
            )
            raise FileNotFoundError(f"Required file not found: {config_path.resolve()}")
        else:
            cfg = load_validated_config(
                file_path=config_path, schema=DataPipelineConfig
            )
            logger.debug("Configuration loaded and validated")

        encoded_time_st = encode_timestamp() if with_hash_key else ""

        dirs = (cfg.paths.bronze, cfg.paths.silver, cfg.paths.gold)
        tmp_dir = cfg.paths.tmp
        for dir in dirs:
            dir = Path(dir)
            if with_hash_key:
                versioned_dir = dir.with_name(f"{dir.name}_{encoded_time_st}")
            else:
                versioned_dir = dir.with_name(f"{dir.name}")
            versioned_dir.mkdir(parents=True, exist_ok=True)
            logger.debug(
                "Ensured directory exists",
                extra={"directory": str(versioned_dir)},
            )
        tmp_dir = Path(tmp_dir)
        tmp_dir.mkdir(parents=True, exist_ok=True)
        logger.info(
            "Data folders are ready",
            extra={
                "run_key": encoded_time_st or None,
                "bronze": cfg.paths.bronze,
                "silver": cfg.paths.silver,
                "gold": cfg.paths.gold,
                "tmp": cfg.paths.tmp,
            },
        )
        return cfg
    except FileNotFoundError as fnfe:
        logger.error("Required configuration file is missing", exc_info=True)
        raise FileNotFoundError(fnfe)
    except Exception as e:
        logger.exception("Failed to set up data folders")
        raise Exception(e)


def run_data_pipeline(
    with_hash_key: bool = False, config_path: Path = Path("./config/data_pipeline.yaml")
) -> dict[str, str]:
    configure_logging()
    with log_context(
        with_hash_key=with_hash_key, config_path=str(config_path)
    ):
        start_time = time.perf_counter()
        logger.info("Starting data pipeline")
        cfg = setup_data_folders(with_hash_key=with_hash_key, config_path=config_path)

        logger.info("Running bronze layer")
        run_bronze_layer(
            inp_path=cfg.paths.raw,
            repo_id=cfg.hf_config.hf_repo_id,
            filename=cfg.hf_config.json_file,
            output_path=cfg.paths.bronze,
            output_filename=cfg.paths.ds_name,
        )
        logger.info("Bronze layer finished")

        logger.info("Running silver layer")
        run_silver_layer(
            inp_filename=cfg.paths.ds_name,
            inp_path=cfg.paths.bronze,
            output_filename=cfg.paths.ds_name,
            output_path=cfg.paths.silver,
        )
        logger.info("Silver layer finished")

        logger.info("Running gold layer")
        run_gold_layer(
            inp_filename=cfg.paths.ds_name,
            inp_path=cfg.paths.silver,
            output_path=cfg.paths.gold,
            train_output_filename=cfg.paths.gold_train_name,
            val_output_filename=cfg.paths.gold_val_name,
            test_output_filename=cfg.paths.gold_test_name,
        )
        logger.info("Gold layer finished")
        logger.info(
            "Data pipeline completed successfully",
            extra={"duration_seconds": round(time.perf_counter() - start_time, 3)},
        )


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the data pipeline.")
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug logging with verbose metadata.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = _parse_args()
    configure_logging(debug=True if args.debug else None, force=True)
    run_data_pipeline()
