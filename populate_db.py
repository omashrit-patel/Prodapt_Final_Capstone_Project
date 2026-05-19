import sqlite3
import pandas as pd
import glob

def populate():
    files = glob.glob('C:/Users/Admin/Desktop/Capstone/data/landing/*.csv')
    if not files:
        print("No landing files found.")
        return

    df = pd.concat([pd.read_csv(f) for f in files])
    
    # Clean data
    df['timestamp'] = pd.to_datetime(df['TimeInterval'], unit='ms')
    df = df.dropna(subset=['timestamp'])
    
    dim_time = df[['timestamp']].copy().drop_duplicates()
    dim_time['time_id'] = dim_time['timestamp'].astype('int64') // 10**9
    dim_time['date'] = dim_time['timestamp'].dt.date
    dim_time['hour'] = dim_time['timestamp'].dt.hour
    dim_time['day'] = dim_time['timestamp'].dt.day
    dim_time['month'] = dim_time['timestamp'].dt.month
    dim_time['weekday'] = dim_time['timestamp'].dt.day_name()
    dim_time = dim_time.drop(columns=['timestamp']).drop_duplicates()

    dim_region = pd.DataFrame({
        'region_id': list(range(1, 21)),
        'region_name': [f"Region-{i}" for i in range(1, 21)],
        'city': ['Unknown']*20
    })

    fact = df.copy()
    fact['time_id'] = fact['timestamp'].astype('int64') // 10**9
    fact['region_id'] = fact['SquareId']
    fact['call_count'] = fact['Call_Count'].fillna(0).astype(int)
    fact['sms_count'] = fact['SMS_Count'].fillna(0).astype(int)
    fact['internet_mb'] = fact['Internet_Usage'].apply(lambda x: x if x >= 0 else 0)
    fact = fact[['time_id', 'region_id', 'call_count', 'sms_count', 'internet_mb']]

    conn = sqlite3.connect('C:/Users/Admin/Desktop/Capstone/warehouse/telecom.db')
    dim_region.to_sql('dim_region', conn, if_exists='replace', index=False)
    dim_time.to_sql('dim_time', conn, if_exists='replace', index=False)
    fact.to_sql('fact_usage', conn, if_exists='replace', index=False)
    print(f"Loaded {len(dim_region)} regions, {len(dim_time)} time records, {len(fact)} facts")
    conn.close()

if __name__ == '__main__':
    populate()
