# Telecom Network Intelligence System - Capstone

An end-to-end data engineering and machine learning system for predicting network congestion and exploring telecom usage.

## Folder Structure
- `data/`: Contains landing, raw, processed, and rejected zones.
- `python/`: EDA notebooks and OOP Python processors.
- `spark/`: PySpark ETL pipeline script.
- `airflow/dags/`: Local pipeline orchestration mimicking an Airflow DAG.
- `warehouse/`: SQLite Star Schema definitions and loader scripts.
- `api/`: FastAPI backend implementation.
- `react-app/`: Vite + React + Chart.js modern frontend dashboard.
- `ml/`: Feature engineering, model training, and prediction scripts.
- `docs/`: Design documents and architecture diagrams.

## Prerequisites
- Python 3.10+
- Node.js (for React frontend)

## Setup & Execution (Windows PowerShell)

### 1. Environment & Dependencies
Open a PowerShell terminal in the project root directory (`C:\Users\Admin\Desktop\Capstone`) and run:
```powershell
# Create a virtual environment
python -m venv venv

# Activate the virtual environment
.\venv\Scripts\activate

# Install all python requirements
pip install -r requirements.txt
```

### 2. Generate Synthetic Data & Populate Database
Generate the raw CSV files, then use the database populator script to load the SQLite warehouse (bypassing PySpark if Hadoop binaries aren't installed on your Windows machine):
```powershell
# Generate raw telecom data
.\venv\Scripts\python.exe generate_data.py

# Populate the SQLite warehouse directly
.\venv\Scripts\python.exe populate_db.py
```
*(Alternatively, you can run the full PySpark pipeline using `.\venv\Scripts\python.exe spark/telecom_pipeline.py` followed by `.\venv\Scripts\python.exe warehouse/load_warehouse.py` if Spark is fully configured).*

### 3. Start the FastAPI Backend
Start the Python backend server on port 8000. It must be run from inside the `api` folder:
```powershell
# Navigate to the API folder
cd api

# Run Uvicorn using the virtual environment python
..\venv\Scripts\python.exe -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```
API Documentation will be available at: http://localhost:8000/docs

### 4. Start the React Frontend Dashboard
Open a **new** PowerShell terminal window in the project root directory, then run:
```powershell
# Navigate to the frontend app
cd react-app

# Install Node modules (Using cmd /c bypasses any PowerShell execution policy blocks for npm)
cmd /c "npm install"

# Start the Vite development server
cmd /c "npm run dev"
```
Open your browser to the local Vite URL, typically: **http://localhost:5173/**

## Features
- **Modern UI**: Dark mode glassmorphism design with responsive components.
- **REST APIs**: Full Pydantic validation and error handling.
- **Big Data ETL**: PySpark partitioned Parquet output.
- **Machine Learning**: RandomForest anomaly and risk prediction.
