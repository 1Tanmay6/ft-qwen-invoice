import json
import pandas as pd
from pathlib import Path


def load_json(path: Path, filename: str) -> list[dict]:
    try:
        filepath = path / Path(filename)
        complete_dataset = json.loads(filepath.read_text())
        return complete_dataset
    except Exception as e:
        raise Exception(e)


def save_to_jsonl(ds: list[dict], path: Path, filename: str) -> bool:
    output_filepath = path / Path(filename)
    try:
        with open(str(output_filepath), "w") as f:
            for data_point in ds:
                f.write(json.dumps(data_point) + "\n")
        return True
    except Exception as e:
        raise Exception(e)


def load_to_df(path: Path, filename: str, lines: bool = False) -> pd.DataFrame:
    try:
        filepath = path / Path(filename)
        df = pd.read_json(filepath.as_posix(), lines=lines)
        return df
    except Exception as e:
        raise Exception(e)


def save_df_to_jsonl(path: Path, filename: str, df: pd.DataFrame) -> bool:
    output_filepath = path / Path(filename)
    try:
        with open(str(output_filepath), "w") as f:
            for data_point in df.to_dict(orient="records"):
                f.write(json.dumps(data_point) + "\n")
        return True
    except Exception as e:
        raise Exception(e)
