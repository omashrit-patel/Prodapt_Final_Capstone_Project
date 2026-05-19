import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

def generate_telecom_data():
    np.random.seed(42)
    start_date = datetime(2023, 10, 1)
    days = 3
    hours = 24
    grid_ids = list(range(1, 21)) # 20 regions

    data = []
    
    for day in range(days):
        current_date = start_date + timedelta(days=day)
        
        for hour in range(hours):
            current_time = current_date + timedelta(hours=hour)
            # convert current_time to unix timestamp in milliseconds to mimic Kaggle
            time_interval = int(current_time.timestamp() * 1000)
            
            for grid_id in grid_ids:
                # Add some base usage, with a peak around hour 18-21
                peak_multiplier = 2.5 if 18 <= hour <= 21 else 1.0
                
                call_count = int(np.random.poisson(50 * peak_multiplier))
                sms_count = int(np.random.poisson(100 * peak_multiplier))
                internet_usage = np.random.normal(500 * peak_multiplier, 100)
                
                # Introduce some anomalies / bad data
                if np.random.rand() < 0.05:
                    internet_usage = -50.0 # invalid negative
                if np.random.rand() < 0.02:
                    call_count = np.nan # null call_count
                if np.random.rand() < 0.01:
                    time_interval = np.nan # missing timestamp
                    
                data.append({
                    'SquareId': grid_id,
                    'TimeInterval': time_interval,
                    'Call_Count': call_count,
                    'SMS_Count': sms_count,
                    'Internet_Usage': internet_usage
                })
                
        # Save one file per day to mimic daily landing files
        df = pd.DataFrame(data)
        file_path = f"data/landing/telecom_activity_{current_date.strftime('%Y%m%d')}.csv"
        df.to_csv(file_path, index=False)
        print(f"Generated {file_path}")
        data = [] # reset for next day

if __name__ == "__main__":
    os.makedirs("data/landing", exist_ok=True)
    generate_telecom_data()
