"""
Step 1: download real reviews and save a sample locally.

We use the public Yelp review dataset on Hugging Face (650k reviews, text + stars).
It has no city, source or timestamp, so the simulator adds those later
(that's normal: real projects often enrich data before using it).

Run:  python scripts/download_data.py --n 100000
Output: data/reviews.parquet
"""
import argparse
from pathlib import Path

import pandas as pd
from datasets import load_dataset

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def main(n: int, seed: int) -> None:
    print("Downloading Yelp reviews from Hugging Face (first run takes a few minutes)...")
    ds = load_dataset("Yelp/yelp_review_full", split="train")

    # Take a random sample so everything stays fast on a laptop.
    ds = ds.shuffle(seed=seed).select(range(min(n, len(ds))))
    df = ds.to_pandas()

    # The dataset stores stars as label 0-4; convert to 1-5.
    df["stars"] = df["label"] + 1
    df = df.drop(columns=["label"])

    # Give every review a stable ID. Useful later for de-duplication.
    df.insert(0, "review_id", [f"r{i:07d}" for i in range(len(df))])

    # Clean up the text: Yelp stores newlines as the two characters "\n".
    df["text"] = df["text"].str.replace(r"\\n", " ", regex=True).str.strip()

    DATA_DIR.mkdir(exist_ok=True)
    out = DATA_DIR / "reviews.parquet"
    df.to_parquet(out, index=False)
    print(f"Saved {len(df):,} reviews to {out}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, default=100_000, help="how many reviews to keep")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    main(args.n, args.seed)
