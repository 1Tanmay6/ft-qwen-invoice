import json
from pathlib import Path
from huggingface_hub import hf_hub_download

TARGET_FIELDS = (
    "client_name",
    "invoice_number",
    "invoice_date",
    "seller_name",
    "invoice_total",
)


def _check_for_samples(path: Path, repo_id: str, filename: str) -> bool:
    filepath = path / Path(filename)
    if filepath.exists():
        print("found the dataset offline")
        return True
    try:
        print("didn't found the dataset offline, downloading from internet")
        hf_hub_download(repo_id=repo_id, filename=filename,
                        repo_type="dataset", local_dir=str(path))
        print("downloaded the dataset")
        return True
    except Exception as e:
        raise Exception(e)


def _load(path: Path, filename: str) -> list[dict]:
    filepath = path / Path(filename)
    complete_dataset = json.loads(filepath.read_text())
    return complete_dataset


def truncate_json_annotation(js: str) -> dict:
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

    return target_json


def remove_unnecessary_keys(path: Path, filename: str) -> list[dict]:
    filtered_dataset = []
    REQUIRED_KEYS = {"json_annotation", "_id", "_rand", "ocr_text", "filepath"}
    correct_counts = 0
    for idx, sample in enumerate(_load(path=path, filename=filename)['samples']):
        if not REQUIRED_KEYS.issubset(sample.keys()):
            continue
        try:
            if sample['json_annotation'] == "" or sample['json_annotation'] == {}:
                continue
            if sample['ocr_text'] == "" or sample['ocr_text'] == {}:
                continue
            correct_counts += 1
            data_point = {
                "id": sample['_id']["$oid"],
                "rand": sample['_rand'],
                "filepath": sample["filepath"],
                "ocr_text": sample["ocr_text"],
                "json_annotation": json.dumps(truncate_json_annotation(sample["json_annotation"]))
            }
            filtered_dataset.append(data_point)

        except Exception as e:
            print("Some Exception Occurred at index %d skipping" % idx)
    print("Found a total of %d valid rows" % correct_counts)
    return filtered_dataset


def save_bronze_to_jsonl(ds: list[dict], path: Path, filename: str) -> bool:
    output_filename = path / Path(filename)
    try:
        with open(str(output_filename), "w") as f:
            for data_point in ds:
                f.write(json.dumps(data_point) + "\n")
        return True
    except Exception as e:
        raise Exception(e)


def run_bronze_layer(
        inp_path: Path,
        repo_id: str,
        filename: str,
        output_path: Path,
        output_filename: str
):

    if _check_for_samples(path=inp_path, repo_id=repo_id, filename=filename):
        print("Completed Dataset Checking")
    else:
        raise Exception("Cannot Load the Raw Dataset")

    ds = remove_unnecessary_keys(path=inp_path, filename=filename)
    print("Truncated the Original JSON")
    if save_bronze_to_jsonl(ds=ds, path=output_path, filename=output_filename):
        print("saved bronze dataset")
    else:
        raise Exception("Failed to save the Bronze JSONL")


run_bronze_layer(
    Path("./data/raw"),
    "Voxel51/high-quality-invoice-images-for-ocr",
    "samples.json",
    Path("./data/parsed/bronze"),
    "ds_out.jsonl"
)
