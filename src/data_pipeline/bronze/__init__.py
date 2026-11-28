from .truncate_json_annotation import check_for_samples, remove_unnecessary_keys, save_to_jsonl
from pathlib import Path


def run_bronze_layer(
        inp_path: Path,
        repo_id: str,
        filename: str,
        output_path: Path,
        output_filename: str
):

    if check_for_samples(path=inp_path, repo_id=repo_id, filename=filename):
        print("Completed Dataset Checking")
    else:
        raise Exception("Cannot Load the Raw Dataset")

    ds = remove_unnecessary_keys(path=inp_path, filename=filename)
    print("Truncated the Original JSON")
    if save_to_jsonl(ds=ds, path=output_path, filename=output_filename):
        print("saved bronze dataset")
    else:
        raise Exception("Failed to save the Bronze JSONL")


__all__ = [run_bronze_layer]
