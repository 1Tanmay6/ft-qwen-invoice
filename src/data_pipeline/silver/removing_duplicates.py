import pandas as pd
import re


def drop_duplicates(bronze_df: pd.DataFrame) -> pd.DataFrame:
    try:
        val_counts = bronze_df['ocr_text'].value_counts(
            ascending=False).reset_index()
        duplicates = val_counts[val_counts['count'] > 1]['ocr_text']
        to_be_removed = []
        for x in duplicates:
            dup_set = bronze_df[bronze_df['ocr_text'] == x]
            to_be_removed.append(dup_set.index.to_list()[0])
        bronze_df = bronze_df.drop(to_be_removed)
        bronze_df.reset_index(drop=True)
        return bronze_df
    except Exception as e:
        raise Exception(e)


def sort_records(df: pd.DataFrame) -> pd.DataFrame:
    def _extract_num_filepath(col):
        pattern = r".*-(\d*).jpg"
        return int(re.search(pattern, col.str).group(1))
    try:
        df = df.sort_values(by='filepath', key=_extract_num_filepath)
        return df
    except Exception as e:
        raise Exception(e)
