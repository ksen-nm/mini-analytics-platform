# Mini Supercell Platform

A complete, end-to-end streaming data pipeline mimicking a mobile gaming company's data architecture (like Supercell). 

It generates fake game telemetry events, streams them securely through Kafka/Redpanda, processes them with Python, lands them in PostgreSQL and MinIO object storage, applies data quality checks using Great Expectations, models the raw data with `dbt`, and displays actionable DAU/Retention/LTV dashboards in Metabase!

## 🌟 Architecture Overview

### 🎥 Pipeline Demo
Watch the end-to-end flow of raw events arriving in MinIO, all the way to beautiful transformed dashboards in Metabase: 
![Pipeline Demo Video](docs/pipeline_demo.webp)

1. **Event Generator** (`services/event_generator`): Simulates player actions (`session_start`, `purchase`, `level_complete`, `session_end`) and actively triggers A/B experiments. Publishes to Redpanda (Kafka).
2. **Data Processor** (`services/processor`): Consumes the streams, performs real-time fraud checking (e.g. extreme purchase amounts), and writes to raw storage.
3. **Data Lake & Warehouse**:
    - **MinIO (Lake)**: Archives raw payloads into S3-compatible partitions.
    - **PostgreSQL (Warehouse)**: `events_raw` hyper-table holding the latest game activity.
4. **Data Quality Gate** (`quality`): Great Expectations (GX) script verifies the database schema, checks for null rules, distinct IDs, and valid game event types to protect downstream dashboards.
5. **Data Transformations** (`dbt/game_dbt`): `dbt` shapes the messy events into structured Data Marts (DAU, Sessions, Experiment Conversions, and Retention Cohorts).
6. **Visualization** (`Metabase`): Interactive Data Dashboard reading off the dbt tables answering core business questions.

## 🚀 Setup & Installation

### Requirements
- Docker & Docker Compose
- Python 3.12+

### 1. Start Infrastructure Services
Boot up the core components (Redpanda, PostgreSQL, Minio, and Metabase)
```bash
docker-compose --project-directory docker up -d
```
Wait a few seconds for services to properly spin up.

### 2. Initialize the Database Schema
```bash
docker exec -i $(docker ps -q --filter "name=postgres") psql -U game -d game_analytics < warehouse/schema.sql
```

### 3. Setup Virtual Environments & Dependencies
Create 3 virtual environments for strictly controlled isolated tools:

**Processor / Generator Pipeline:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r services/event_generator/requirements.txt
pip install -r services/processor/requirements.txt
```

**dbt (Data Build Tool):**
```bash
python3 -m venv .venv-dbt
source .venv-dbt/bin/activate
pip install dbt-postgres
```

**Great Expectations:**
```bash
python3 -m venv .venv-ge
source .venv-ge/bin/activate
pip install great_expectations psycopg2-binary
```

### 4. Configure `dbt` Profile
Place a `profiles.yml` file into `~/.dbt/profiles.yml` on your machine:
```yaml
game_dbt:
  target: dev
  outputs:
    dev:
      type: postgres
      host: localhost
      user: game
      password: game
      port: 5432
      dbname: game_analytics
      schema: public
      threads: 4
```

---

## 🎮 Running The Pipeline

### Start the Microservices (Terminal 1)
Run the processor to listen to Redpanda and pipe to database/S3:
```bash
source .venv/bin/activate
cd services/processor
python processor.py
```

### Start the Generators (Terminal 2)
Publish hundreds of realistic game telemetry actions:
```bash
source .venv/bin/activate
cd services/event_generator
python generate.py
```

### Run Data Quality + Analytics (Terminal 3)
We've set up a unified bash script that triggers the Quality Data Gate. If it passes successfully without corrupt rows, it signals `dbt` to generate the views!
```bash
chmod +x run_pipeline.sh
./run_pipeline.sh
```

---

## 📊 Viewing the Dashboards

Navigate to **[Metabase (http://localhost:3000)](http://localhost:3000)**! 
Login, add PostgreSQL as a data source (`localhost` won't work inside the container, use `host.docker.internal` or the DB's container IP, username `game`, password `game`, DB `game_analytics`). Afterwards, synchronize the database via Admin settings and visualize your custom dbt views like `analytics.retention_cohorts`! Or check out the raw blobs saved via **[MinIO (http://localhost:9001)](http://localhost:9001)** (Username `admin`, password `password123`).

## Project Structure
```text
.
├── docker/
│   └── docker-compose.yml       # Infrastructure configs
├── services/
│   ├── event_generator/         # Telemetry Mocker
│   └── processor/               # Kafka consumer & database loader
├── warehouse/
│   └── schema.sql               # DB Definitions
├── quality/                     
│   └── run_quality_checks.py    # Great Expectations Python tests
├── dbt/
│   └── game_dbt/                # SQL Transformation logics
└── run_pipeline.sh              # Quality & dbt orchestration
```
