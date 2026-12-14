"""
Step 2: look at the data before building anything.

Run:  python scripts/explore.py
"""
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data" / "reviews.parquet"

df = pd.read_parquet(DATA)

print(f"Rows: {len(df):,}\n")

print("Reviews per app:")
print(df["app"].value_counts().to_string(), "\n")

print("Date range:", df["posted_at"].min(), "to", df["posted_at"].max(), "\n")

print("Average stars per app:")
print(df.groupby("app")["stars"].mean().round(2).to_string(), "\n")

print("Star distribution (% of reviews):")
print((df["stars"].value_counts(normalize=True).sort_index() * 100).round(1), "\n")

lengths = df["text"].str.split().str.len()
print("Review length in words:")
print(lengths.describe(percentiles=[0.5, 0.9, 0.99]).round(0), "\n")

print("Empty or very short reviews (< 5 words):", int((lengths < 5).sum()))
print("Exact duplicate texts:", int(df["text"].duplicated().sum()), "\n")

print("Three random 1-star reviews:")
for t in df[df["stars"] == 1]["text"].sample(3, random_state=1):
    print(" -", t[:200], "...")
