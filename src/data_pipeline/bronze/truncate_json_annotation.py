import json
from pathlib import Path

from huggingface_hub import hf_hub_download

from utils.loading_saving import load_json, save_to_jsonl  # noqa: F401
from utils.logging_utils import get_logger, is_debug

logger = get_logger(__name__)

TARGET_FIELDS = (
    "client_name",
    "invoice_number",
    "invoice_date",
    "seller_name",
    "invoice_total",
)


def check_for_samples(path: Path, repo_id: str, filename: str) -> bool:
    filepath = path / Path(filename)
    logger.debug(
        "Checking for local dataset file",
        extra={"filepath": str(filepath), "repo_id": repo_id},
    )
    if filepath.exists():
        logger.info("Found the dataset offline", extra={"filepath": str(filepath)})
        return True
    try:
        logger.info(
            "Dataset not found offline, downloading from the internet",
            extra={"repo_id": repo_id, "filename": filename, "path": str(path)},
        )
        hf_hub_download(
            repo_id=repo_id, filename=filename, repo_type="dataset", local_dir=str(path)
        )
        logger.info(
            "Downloaded the dataset",
            extra={"repo_id": repo_id, "filename": filename},
        )
        return True
    except Exception as e:
        logger.exception(
            "Failed to download the dataset",
            extra={"repo_id": repo_id, "filename": filename},
        )
        raise Exception(e)


def truncate_json_annotation(js: str) -> dict:
    logger.debug(
        "Truncating JSON annotation",
        extra={"annotation_length": len(js) if isinstance(js, str) else None},
    )
    annotation = json.loads(js)

    invoice = annotation["invoice"]
    subtotal = annotation["subtotal"]

    target_json = {
        "client_name": invoice.get("client_name") or "",
        "invoice_number": invoice.get("invoice_number") or "",
        "invoice_date": invoice.get("invoice_date") or "",
        "seller_name": invoice.get("seller_name") or "",
        "invoice_total": subtotal.get("total") or "",
    }

    assert tuple(target_json.keys()) == TARGET_FIELDS
    logger.debug("Annotation truncated", extra={"fields": list(target_json.keys())})
    return target_json


def remove_unnecessary_keys(path: Path, filename: str) -> list[dict]:
    filtered_dataset = []
    REQUIRED_KEYS = {"json_annotation", "_id", "_rand", "ocr_text", "filepath"}
    correct_counts = 0
    skipped_invalid = 0
    skipped_exception = 0
    logger.debug(
        "Loading raw dataset for filtering",
        extra={"path": str(path), "filename": filename},
    )
    for idx, sample in enumerate(load_json(path=path, filename=filename)["samples"]):
        if not REQUIRED_KEYS.issubset(sample.keys()):
            skipped_invalid += 1
            logger.debug(
                "Skipping sample with missing required keys",
                extra={"index": idx, "missing": sorted(REQUIRED_KEYS - set(sample.keys()))},
            )
            continue
        try:
            if sample["json_annotation"] == "" or sample["json_annotation"] == {}:
                skipped_invalid += 1
                logger.debug("Skipping sample with empty annotation", extra={"index": idx})
                continue
            if sample["ocr_text"] == "" or sample["ocr_text"] == {}:
                skipped_invalid += 1
                logger.debug("Skipping sample with empty OCR text", extra={"index": idx})
                continue
            correct_counts += 1
            data_point = {
                "id": sample["_id"]["$oid"],
                "rand": sample["_rand"],
                "filepath": sample["filepath"],
                "ocr_text": sample["ocr_text"],
                "json_annotation": json.dumps(
                    truncate_json_annotation(sample["json_annotation"])
                ),
            }
            filtered_dataset.append(data_point)

        except Exception as e:
            skipped_exception += 1
            logger.warning(
                "Some exception occurred while processing sample; skipping",
                extra={"index": idx, "error": str(e)},
                exc_info=is_debug(),
            )
    logger.info(
        "Filtered raw dataset samples",
        extra={
            "valid_rows": correct_counts,
            "skipped_invalid": skipped_invalid,
            "skipped_exception": skipped_exception,
        },
    )
    return filtered_dataset
