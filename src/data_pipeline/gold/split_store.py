import pandas as pd


def random_shuffle(silver_df: pd.DataFrame, seed=42) -> pd.DataFrame:
    try:
        gold_df = silver_df.sample(
            frac=1, random_state=seed).reset_index(drop=True)
        return gold_df
    except Exception as e:
        raise Exception(e)


def split(gold_df: pd.DataFrame, split=(0.8, 0.1, 0.1)) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    try:
        train, val, _ = split
        size_df = gold_df.shape[0]
        train_idx = round(size_df * train)
        val_idx = round(size_df * (train + val))
        # _ = round(size_df * (train + val + test))

        train_df = gold_df[0:train_idx]
        val_df = gold_df[train_idx:val_idx]
        test_df = gold_df[val_idx:]

        print("Training split: %d \n Validation split: %d \n Testing split: %d" %
              (train_df.shape[0], val_df.shape[0], test_df.shape[0]))

        return train_df, val_df, test_df
    except Exception as e:
        raise Exception(e)
