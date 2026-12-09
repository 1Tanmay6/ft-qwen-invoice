from .split_store import random_shuffle, split
from ...utils.loading_saving import load_to_df, save_df_to_jsonl
from pathlib import Path


def run_gold_layer(
    inp_path: Path,
    inp_filename: str,
    output_path: Path,
    train_output_filename: str,
    val_output_filename: str,
    test_output_filename: str
):

    silver_df = load_to_df(
        path=inp_path,
        filename=inp_filename,
        lines=True
    )

    df = random_shuffle(silver_df=silver_df)
    train_df, val_df, test_df = split(gold_df=df)

    save_df_to_jsonl(
        path=output_path,
        filename=train_output_filename,
        df=train_df
    )

    save_df_to_jsonl(
        path=output_path,
        filename=val_output_filename,
        df=val_df
    )

    save_df_to_jsonl(
        path=output_path,
        filename=test_output_filename,
        df=test_df
    )


__all__ = [run_gold_layer]
