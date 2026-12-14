"""
Step 1: download real Indian app reviews from the Google Play Store.

We fetch recent public reviews of Indian food-delivery and quick-commerce apps.
They include real complaints (late delivery, refunds, cold food, app bugs)
and plenty of Hinglish, which the pipeline will have to handle.

We keep only what the pipeline needs. Reviewer names and profile pictures are
dropped on purpose: personal data we don't need is personal data we don't store.

Run:   python scripts/download_data.py --per-app 20000
Output: data/reviews.parquet
"""
import argparse
import time
from pathlib import Path

import pandas as pd
from google_play_scraper import Sort, reviews

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# Play Store app IDs (the id=... part of the app's Play Store URL).
APPS = {
    "Swiggy": "in.swiggy.android",
    "Zomato": "com.application.zomato",
    "Blinkit": "com.grofers.customerapp",
    "Zepto": "com.zeptoconsumerapp",
}

BATCH = 200  # the Play Store returns at most about 200 reviews per request


def fetch_app(app_name: str, app_id: str, limit: int) -> list[dict]:
    rows, token = [], None
    while len(rows) < limit:
        batch, token = reviews(
            app_id,
            lang="en",          # English + Hinglish reviews
            country="in",       # Indian Play Store
            sort=Sort.NEWEST,
            count=min(BATCH, limit - len(rows)),
            continuation_token=token,
        )
        if not batch:
            break
        for r in batch:
            rows.append({
                "play_review_id": r["reviewId"],
                "app": app_name,
                "text": r["content"],
                "stars": r["score"],
                "posted_at": r["at"],
                "thumbs_up": r["thumbsUpCount"],
            })
        print(f"  {app_name}: {len(rows):,} reviews", end="\r")
        if token is None:
            break
        time.sleep(0.5)  # be polite to the server
    print()
    return rows


def main(per_app: int) -> None:
    all_rows = []
    for name, app_id in APPS.items():
        print(f"Fetching {name} ({app_id})...")
        try:
            all_rows += fetch_app(name, app_id, per_app)
        except Exception as e:  # one app failing shouldn't stop the others
            print(f"  Skipped {name}: {e}")

    df = pd.DataFrame(all_rows)
    df = df.dropna(subset=["text"])
    df["text"] = df["text"].str.strip()
    df = df[df["text"] != ""]
    df = df.drop_duplicates(subset="play_review_id")

    # Our own stable ID, separate from the Play Store's.
    df.insert(0, "review_id", [f"r{i:07d}" for i in range(len(df))])

    DATA_DIR.mkdir(exist_ok=True)
    out = DATA_DIR / "reviews.parquet"
    df.to_parquet(out, index=False)
    print(f"\nSaved {len(df):,} reviews to {out}")
    print(df["app"].value_counts().to_string())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--per-app", type=int, default=20_000, help="reviews to fetch per app")
    args = parser.parse_args()
    main(args.per_app)
