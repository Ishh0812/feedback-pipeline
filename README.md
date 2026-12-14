# Customer Feedback Intelligence Pipeline

An end-to-end AI pipeline that ingests a live stream of customer reviews, tags each one with
pretrained models (sentiment, topic, city), stores the results, detects complaint spikes and
shows them on a dashboard with alerts. Everything runs in Docker.

```
Review stream -> Kafka -> Cleaning -> AI enrichment -> Database -> Airflow + dbt -> Dashboard + alerts
```

## Roadmap

| Weeks | Version | Goal |
|---|---|---|
| 1-3 | Foundations | Data, Postgres in Docker, first AI tagging, FastAPI |
| 4-6 | Version 1 | Events -> AI tags -> Postgres -> Streamlit dashboard |
| 7-9 | Version 2 | Kafka, workers, retries, full docker compose |
| 10-12 | Version 3 | Airflow, dbt, spike alerts, Grafana |
| 13-14 | Polish | Evaluation, load test, CI/CD, demo video |

## Setup

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt

python scripts/download_data.py --n 100000   # saves data/reviews.parquet
python scripts/explore.py                    # look at the data
python -m src.ingest.simulator --rate 5 --limit 20   # watch a live stream
```

## Project structure

```
scripts/          one-off scripts (download, explore)
src/ingest/       review stream simulator
data/             local data (not committed to Git)
```
