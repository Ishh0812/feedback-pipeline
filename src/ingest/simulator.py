"""
Review stream simulator: pretends to be the app sending reviews live.

Each real Play Store review becomes one event (a small JSON message). The Play
Store doesn't share the reviewer's city, so we add a city and a source. In Version 1 the events go to a JSONL file or the screen.
In Version 2 we only change `send()` to push them to Kafka; nothing else changes.

Examples:
  python -m src.ingest.simulator --rate 5 --limit 20          # print 5/sec to screen
  python -m src.ingest.simulator --out data/events.jsonl --limit 10000 --rate 0   # write fast to file
  python -m src.ingest.simulator --spike-city Bangalore --limit 200               # inject a complaint spike
"""
import argparse
import json
import random
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parents[2] / "data" / "reviews.parquet"

# Rough weights so bigger cities send more reviews.
CITIES = {"Mumbai": 22, "Delhi": 20, "Bangalore": 18, "Hyderabad": 12,
          "Chennai": 10, "Pune": 9, "Kolkata": 9}
SOURCES = {"app": 70, "website": 20, "support_ticket": 10}


def pick(weights: dict) -> str:
    return random.choices(list(weights), weights=list(weights.values()))[0]


def make_event(row, spike_city: str | None) -> dict:
    city = pick(CITIES)
    # Spike mode: make most 1-2 star reviews come from one city, so the
    # alerting stage later has something real to detect.
    if spike_city and row.stars <= 2 and random.random() < 0.7:
        city = spike_city
    return {
        "review_id": row.review_id,
        "text": row.text,
        "stars": int(row.stars),
        "app": row.app,
        "city": city,
        "source": pick(SOURCES),
        "posted_at": pd.Timestamp(row.posted_at).isoformat(),  # when the user wrote it
        "created_at": datetime.now(timezone.utc).isoformat(),   # when our stream sent it
    }


def send(event: dict, out_file) -> None:
    """The one place that decides where events go. Kafka replaces this in Version 2."""
    out_file.write(json.dumps(event, ensure_ascii=False) + "\n")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--rate", type=float, default=5, help="events per second (0 = as fast as possible)")
    p.add_argument("--limit", type=int, default=100, help="how many events to send")
    p.add_argument("--out", type=str, default=None, help="JSONL file to write to (default: screen)")
    p.add_argument("--spike-city", type=str, default=None, help="city to send a complaint spike from")
    p.add_argument("--seed", type=int, default=None)
    args = p.parse_args()

    if args.seed is not None:
        random.seed(args.seed)

    df = pd.read_parquet(DATA)
    df = df.sample(n=min(args.limit, len(df)), random_state=args.seed)
    out_file = open(args.out, "a", encoding="utf-8") if args.out else sys.stdout
    delay = 1 / args.rate if args.rate > 0 else 0

    sent = 0
    try:
        for row in df.itertuples(index=False):
            send(make_event(row, args.spike_city), out_file)
            sent += 1
            if delay:
                time.sleep(delay)
    except KeyboardInterrupt:
        pass  # Ctrl+C stops the stream cleanly
    finally:
        if args.out:
            out_file.close()
        print(f"Sent {sent} events", file=sys.stderr)


if __name__ == "__main__":
    main()
