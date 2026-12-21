from utils.config_utils.schemas import InferenceConfig, ModelParamsConfig, DataConfig
import pandas as pd
from pathlib import Path
from utils import encode_timestamp, load_validated_config
from utils.logging_utils import (
    configure_logging,
    get_logger,
    log_context,
)
from inference.baseline_inference import BaselineInferenceUtility

logger = get_logger(__name__)


def load_baseline_inference_cfg(config_path: Path) -> InferenceConfig:
    try:
        if not config_path.exists():
            logger.error(
                "Configuration file not found",
                extra={"config_path": str(config_path.resolve())},
            )
            raise FileNotFoundError(
                f"Required file not found: {config_path.resolve()}")
        else:
            cfg = load_validated_config(
                file_path=config_path, schema=InferenceConfig
            )
            return cfg
            logger.debug("Configuration loaded and validated")
    except FileNotFoundError as fnfe:
        logger.error(
            "Required configuration file is missing", exc_info=True)
        raise FileNotFoundError(fnfe)
    except Exception as e:
        logger.exception("Failed to set up data folders")
        raise Exception(e)


def load_dataset(data_cfg: DataConfig) -> pd.DataFrame:
    df = pd.read_json(data_cfg.test, lines=True)
    return df


def run_baseline_inference(config_path: Path = Path("./config/baseline_inference.yaml")):
    outputs = []
    cfg = load_baseline_inference_cfg(config_path=config_path)
    _bsui = BaselineInferenceUtility(cfg=cfg)

    _ = _bsui.initialise_tokenizer()
    _ = _bsui.initialise_model()

    df = load_dataset(data_cfg=cfg.data)
    idx = 0
    for rec in df.itertuples():
        output = _bsui.infer(ocr_text=rec.ocr_text)
        outputs.append(
            {
                "id": rec.id,
                "model_inference": output['decoded_text'],
                "expected_output": rec.json_annotation
            }
        )
        print(f"Completed {idx+1}/{len(df)}")
        idx += 1

    output_df = pd.DataFrame(outputs)
    output_df.to_csv("data/baseline_inference.csv")


print(run_baseline_inference())
