# Real-Time Card Fraud Detection Pipeline

A pipeline that scores card payments for fraud one at a time, within milliseconds. It decides to approve, ask for extra proof (OTP-style), or flag, saves every verdict with plain-language reasons, and shows the results on a live dashboard. Built on a public **simulated** card-payment dataset, with payments replayed as a live stream.

**[Watch the demo video (Google Drive, about 6 minutes)](https://drive.google.com/file/d/1M7vOE5UBoYEDGPvTW-4kdyorrAQNGa4M/view?usp=sharing)**: payments stream through Kafka, Spark runs the fraud checker on each one, and the results appear live. The video is trimmed to remove waiting time; a full 3,000-payment run takes several minutes.

## Architecture

```mermaid
flowchart LR
A[Replayed payments] --> B[Kafka: payments topic]
B --> C[Checker: features, XGBoost model, decision rules]
C --> D[(PostgreSQL)]
D --> E[Streamlit dashboard]
D --> F[Grading against hidden labels]
```

Three versions share the same checker code:

- **Version 1:** a Python script hands each payment straight to the checker.
- **Version 2:** payments go through **Kafka**, so none are lost if the checker stops.
- **Version 3:** **Spark Structured Streaming** reads the Kafka topic (runs in Docker, local mode).

## Results (replay set, simulated data)

Graded on 30,000 held-out payments containing 130 fraud cases:

- Fraud caught (flagged or asked for proof): **94.6%** (123 of 130); flagged outright: 79.2% (103 of 130)
- Honest payments flagged: **0.16%** (47 of 29,870); asked for proof: 0.96% (286)
- Checking time: median **22.8 ms**, 95th percentile 129.9 ms
- Model: XGBoost, validation PR-AUC 0.913, trained on a time-based split
- Versions 2 and 3 gave the same verdicts as Version 1 on the same 2,000 payments
- Restart test: the checker was stopped after 555 of 2,000 payments, and after restarting no payments were lost

Accuracy is not used as the main measure: with fraud under 1% of payments, approving everything would score about 99.6% and catch nothing.

## Tech stack

Python, pandas, scikit-learn, XGBoost, Kafka, Spark Structured Streaming, PostgreSQL, Docker and Docker Compose, Streamlit, Git.

## What is in the repo

- `notebooks/`: data exploration, fraud patterns, features, model training, decision rules
- `src/`: `features.py`, `checker.py`, `decision.py`, `reasons.py`, `db.py`, `run_v1.py`, `run_v2.py`, `run_v3.py`, `replay_producer.py`, `dashboard.py`, `grade.py`
- `sql/create_tables.sql`, `docker-compose.yml`, `Dockerfile.spark`, `models/fraud_model.joblib`, `docs/`

## How to run

1. Create a Python virtual environment and run `pip install -r requirements.txt`.
2. Download the Kaggle dataset “Credit Card Transactions Fraud Detection Dataset” into `data/` (`fraudTrain.csv`, `fraudTest.csv`). Run the notebooks to rebuild `data/features.parquet`.
3. `docker compose up -d db`, then create the tables: `docker exec -i fraud_db psql -U fraud_user -d fraud_db < sql/create_tables.sql`.
4. Version 1: `python src/run_v1.py 2000 20`. Dashboard: `streamlit run src/dashboard.py`. Grading: `python src/grade.py`.
5. Versions 2 and 3 need Kafka (`docker compose up -d`) and the topic `payments`.

## Honest limits

- The data is **simulated US card payments**, not UPI and not real bank data. The results show that the pipeline works, not how it would perform at a real bank.
- 130 fraud cases is a small sample, so the percentages are uncertain by a few points.
- Score cutoffs were chosen on a validation set, and the replay set was kept untouched until grading.
- The checker keeps each card's history in memory, so a restart loses the history of payments seen in that run. A production system would keep this state in a database or Spark's state store.
- Spark runs in local mode on one machine. The Spark image installs its libraries from a local `wheels/` folder (a workaround for a slow connection), so building it elsewhere means replacing that step with a normal `pip install`.
- The database password in `docker-compose.yml` is a throwaway one for local practice.
