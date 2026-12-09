from pathlib import Path
from .removing_duplicates import drop_duplicates, save_df_to_jsonl, load_to_df, sort_records


def run_silver_layer(
        inp_path: Path,
        inp_filename: str,
        output_path: Path,
        output_filename: str
):
    bronze_df = load_to_df(
        path=inp_path,
        filename=inp_filename,
        lines=True
    )

    silver_df = drop_duplicates(bronze_df=bronze_df)
    silver_df = sort_records(df=silver_df)

    save_df_to_jsonl(
        path=output_path,
        filename=output_filename,
        df=silver_df
    )


__all__ = [run_silver_layer]
