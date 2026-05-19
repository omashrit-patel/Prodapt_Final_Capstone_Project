# Telecom Network Intelligence System - Design Document

## 1. Problem Statement & Machine Learning Overview
**Problem:** Congestion and network anomaly prediction.
**Why it is useful:** Predicting congestion allows the telecom operator to proactively route traffic, alert maintenance teams, and improve the user experience before outages or severe slowdowns occur.
**Labeling Rule:** Since the original dataset lacks explicit labels, we assign a "HIGH" risk label to regions whose average usage exceeds the 90th percentile of all regions. "MEDIUM" risk is assigned to the 75th-90th percentile, and "LOW" risk to the rest.

## 2. Architecture & Data Flow
The system follows a batch-processing architecture:
1. **Landing Zone:** Raw CSV files are dropped into `data/landing/`.
2. **Airflow DAG:** Validates the CSV schema. Valid files move to `data/raw/`, invalid to `data/rejected/`.
3. **PySpark ETL:** Reads from `data/raw/`, cleans anomalies, standardizes column names, computes daily/hourly aggregations, maps grid IDs to regions, and writes Parquet output to `data/processed/`.
4. **Data Warehouse:** A local SQLite database modeled as a Star Schema ingests the processed Parquet files.
5. **FastAPI & React:** The backend exposes REST APIs hitting the warehouse, consumed by a modern React UI.
6. **Machine Learning:** Features are engineered from the warehouse. A Random Forest model predicts congestion risks, exposed via a FastAPI endpoint.

## 3. Batch vs Streaming Analysis

| Data Flow | Processing Paradigm | Justification |
| :--- | :--- | :--- |
| Network activity logs from cell towers | Streaming | High volume, continuous data that requires real-time anomaly detection. |
| Daily usage summary | Batch | Can be computed at the end of the day; real-time freshness is not strictly necessary. |
| Monthly billing reports | Batch | Absolute accuracy is required at a specific point in time (end of billing cycle). |
| Network congestion alerts | Streaming | Operations teams need to know immediately when congestion thresholds are breached. |
| Customer dashboard data | Batch/Micro-batch | Typically acceptable to be a few minutes or hours stale, depending on the SLA. |

## 4. Warehouse Modelling (Star Schema)
We chose a **Star Schema** to optimize read-heavy analytical queries for the dashboard.
- **`fact_usage`**: Contains the core metrics (`call_count`, `sms_count`, `internet_mb`).
- **`dim_time`**: Allows easy slicing by date, hour, day, month, and weekday.
- **`dim_region`**: Maps `region_id` to human-readable region names and cities.
This separation normalizes the dimensions and speeds up aggregations compared to a single flat table.

## 5. Storage Strategy
- **Raw Layer (CSV):** CSV is the standard format for legacy network exports and is easily human-readable for landing zones.
- **Processed Layer (Parquet):** Parquet is a columnar storage format highly optimized for analytical queries. It provides strong compression and fast aggregations. We partition by `date` to enable partition-pruning in PySpark when computing daily metrics.
- **Warehouse Layer (SQLite):** Used for low-latency SQL querying by the FastAPI backend to serve the React frontend dashboard.

## 6. Failure Handling Scenarios
- **Missing Input File:** The DAG's `detect_files` task will exit gracefully with a success state (idempotency) and log that no new files were found.
- **Corrupt Rows/Invalid Schema:** The `validate_files` task reads the CSV header. If it doesn't match the expected schema, the file is safely isolated in `data/rejected/`, preventing pipeline corruption.
- **Duplicate Files:** The `move_files` task checks if the file already exists in `data/raw/`. If it does, the duplicate is moved to `data/rejected/` to prevent duplicate records in the processed layer.
