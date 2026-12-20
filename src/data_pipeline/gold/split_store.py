import pandas as pd

from utils.logging_utils import get_logger

logger = get_logger(__name__)


def random_shuffle(silver_df: pd.DataFrame, seed=42) -> pd.DataFrame:
    try:
        logger.debug("Shuffling silver records", extra={"rows": len(silver_df), "seed": seed})
        gold_df = silver_df.sample(frac=1, random_state=seed).reset_index(drop=True)
        return gold_df
    except Exception as e:
        logger.exception("Failed to shuffle records", extra={"seed": seed})
        raise Exception(e)


def split(
    gold_df: pd.DataFrame, split=(0.8, 0.1, 0.1)
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    try:
        train, val, _ = split
        size_df = gold_df.shape[0]
        train_idx = round(size_df * train)
        val_idx = round(size_df * (train + val))
        # _ = round(size_df * (train + val + test))

        train_df = gold_df[0:train_idx]
        val_df = gold_df[train_idx:val_idx]
        test_df = gold_df[val_idx:]

        logger.info(
            "Training split: %d \n Validation split: %d \n Testing split: %d"
            % (train_df.shape[0], val_df.shape[0], test_df.shape[0]),
            extra={
                "total_rows": size_df,
                "train_rows": train_df.shape[0],
                "val_rows": val_df.shape[0],
                "test_rows": test_df.shape[0],
                "split_ratios": list(split),
                "train_idx": train_idx,
                "val_idx": val_idx,
            },
        )
        logger.debug(
            "Split boundaries computed",
            extra={"train_idx": train_idx, "val_idx": val_idx, "total_rows": size_df},
        )

        return train_df, val_df, test_df
    except Exception as e:
        logger.exception("Failed to split dataset")
        raise Exception(e)
