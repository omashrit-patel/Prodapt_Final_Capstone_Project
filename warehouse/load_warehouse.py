import sqlite3
import pandas as pd
import os
from glob import glob

def get_db_connection():
    db_path = 'C:/Users/Admin/Desktop/Capstone/warehouse/telecom.db'
    conn = sqlite3.connect(db_path)
    return conn

def init_db():
    conn = get_db_connection()
    with open('C:/Users/Admin/Desktop/Capstone/warehouse/schema.sql', 'r') as f:
        conn.executescript(f.read())
    conn.commit()
    conn.close()

def load_data():
    conn = get_db_connection()
    
    # Check if processed data exists
    parquet_files = glob('C:/Users/Admin/Desktop/Capstone/data/processed/usage/**/*.parquet', recursive=True)
    if not parquet_files:
        print("No processed data found.")
        return
        
    df = pd.concat([pd.read_parquet(f) for f in parquet_files])
    
    # Prepare dim_region
    dim_region = df[['grid_id', 'region_name']].drop_duplicates().dropna()
    dim_region = dim_region.rename(columns={'grid_id': 'region_id'})
    # Default city based on region mapping logic (simplified here)
    dim_region['city'] = dim_region['region_name'].apply(lambda x: x.split('-')[0] if pd.notnull(x) else 'Unknown')
    
    # Prepare dim_time
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    dim_time = df[['timestamp', 'date', 'hour']].drop_duplicates()
    # Create time_id from timestamp
    dim_time['time_id'] = dim_time['timestamp'].astype('int64') // 10**9
    dim_time['day'] = dim_time['timestamp'].dt.day
    dim_time['month'] = dim_time['timestamp'].dt.month
    dim_time['weekday'] = dim_time['timestamp'].dt.day_name()
    dim_time = dim_time.drop(columns=['timestamp'])
    
    # Prepare fact_usage
    fact = df.copy()
    fact['time_id'] = fact['timestamp'].astype('int64') // 10**9
    fact['region_id'] = fact['grid_id']
    fact['internet_mb'] = fact['internet_usage']
    fact = fact[['time_id', 'region_id', 'call_count', 'sms_count', 'internet_mb']]
    
    # Load into DB
    dim_region.to_sql('dim_region', conn, if_exists='replace', index=False)
    dim_time.to_sql('dim_time', conn, if_exists='replace', index=False)
    fact.to_sql('fact_usage', conn, if_exists='replace', index=False)
    
    print(f"Loaded {len(dim_region)} regions, {len(dim_time)} time records, and {len(fact)} fact records into warehouse.")
    
    # Test query
    test_query = """
    SELECT r.region_name, t.hour, SUM(f.call_count) AS total_calls 
    FROM fact_usage f 
    JOIN dim_time t ON f.time_id = t.time_id 
    JOIN dim_region r ON f.region_id = r.region_id 
    GROUP BY r.region_name, t.hour 
    ORDER BY total_calls DESC 
    LIMIT 10;
    """
    res = pd.read_sql_query(test_query, conn)
    print("Test Query Result:")
    print(res)
    
    conn.close()

if __name__ == "__main__":
    init_db()
    load_data()
