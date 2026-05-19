import os
import shutil
import subprocess
from datetime import datetime
import pandas as pd

# This script simulates the Airflow DAG structure for local execution

LANDING_DIR = 'C:/Users/Admin/Desktop/Capstone/data/landing'
RAW_DIR = 'C:/Users/Admin/Desktop/Capstone/data/raw'
REJECTED_DIR = 'C:/Users/Admin/Desktop/Capstone/data/rejected'

def detect_files():
    """list new CSVs in data/landing/."""
    files = [f for f in os.listdir(LANDING_DIR) if f.endswith('.csv')]
    print(f"Detected {len(files)} files in landing zone.")
    return files

def validate_files(files):
    """check column match against expected schema, check nulls. Return True/False."""
    expected_columns = {'SquareId', 'TimeInterval', 'Call_Count', 'SMS_Count', 'Internet_Usage'}
    valid_files = []
    invalid_files = []
    
    for f in files:
        path = os.path.join(LANDING_DIR, f)
        try:
            df = pd.read_csv(path, nrows=5) # just read header
            if set(df.columns) == expected_columns:
                valid_files.append(f)
            else:
                invalid_files.append(f)
        except Exception as e:
            invalid_files.append(f)
            
    return valid_files, invalid_files

def move_files(valid_files, invalid_files):
    """valid files -> data/raw/, invalid files -> data/rejected/. Log status."""
    for f in valid_files:
        src = os.path.join(LANDING_DIR, f)
        dst = os.path.join(RAW_DIR, f)
        # Avoid overwriting or handle duplicates
        if os.path.exists(dst):
            print(f"Duplicate file detected: {f}, moving to rejected.")
            shutil.move(src, os.path.join(REJECTED_DIR, f))
        else:
            shutil.move(src, dst)
            
    for f in invalid_files:
        src = os.path.join(LANDING_DIR, f)
        dst = os.path.join(REJECTED_DIR, f)
        shutil.move(src, dst)
        
    return len(valid_files) > 0

def log_status(valid_count, invalid_count):
    print(f"Moved {valid_count} files to raw, {invalid_count} files to rejected.")

def run_spark_job():
    """wrap a call to telecom_pipeline.py. Handle failures with try/except."""
    try:
        print("Running PySpark job...")
        subprocess.run(['C:/Users/Admin/Desktop/Capstone/venv/Scripts/python.exe', 'C:/Users/Admin/Desktop/Capstone/spark/telecom_pipeline.py'], check=True)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Spark job failed: {e}")
        return False

def load_warehouse():
    """load processed Parquet into SQL warehouse tables."""
    try:
        print("Loading data to warehouse...")
        subprocess.run(['C:/Users/Admin/Desktop/Capstone/venv/Scripts/python.exe', 'C:/Users/Admin/Desktop/Capstone/warehouse/load_warehouse.py'], check=True)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Warehouse load failed: {e}")
        return False

def notify(success):
    """print or log success/failure."""
    if success:
        print("PIPELINE SUCCESS: Data successfully loaded into warehouse.")
    else:
        print("PIPELINE FAILED: Check logs for details.")

def run_dag():
    print("--- Starting Telecom DAG ---")
    files = detect_files()
    if not files:
        notify(True) # Nothing to do
        return
        
    valid_files, invalid_files = validate_files(files)
    has_valid = move_files(valid_files, invalid_files)
    log_status(len(valid_files), len(invalid_files))
    
    if has_valid:
        if run_spark_job():
            if load_warehouse():
                notify(True)
            else:
                notify(False)
        else:
            notify(False)
    else:
        notify(True)

if __name__ == "__main__":
    run_dag()
