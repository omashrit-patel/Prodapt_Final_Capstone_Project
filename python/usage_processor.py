import pandas as pd
import numpy as np
from datetime import datetime

class UsageProcessor:
    def __init__(self):
        self.df = None

    def load_data(self, path: str):
        """Loads a CSV into a pandas DataFrame."""
        self.df = pd.read_csv(path)
        return self.df

    def clean_data(self):
        """Cleans the data by casting timestamps, dropping invalid rows."""
        if self.df is None:
            raise ValueError("No data loaded. Call load_data() first.")
        
        # Convert TimeInterval from ms to datetime
        self.df['timestamp'] = pd.to_datetime(self.df['TimeInterval'], unit='ms', errors='coerce')
        self.df = self.df.dropna(subset=['timestamp'])
        
        # Extract hour and day
        self.df['hour'] = self.df['timestamp'].dt.hour
        self.df['day'] = self.df['timestamp'].dt.day
        self.df['date'] = self.df['timestamp'].dt.date
        
        # Drop invalid numeric usage fields
        # Negative internet_usage
        self.df = self.df[self.df['Internet_Usage'] >= 0]
        # Null call_count
        self.df = self.df.dropna(subset=['Call_Count'])
        
        # Normalize column names to snake_case
        self.df = self.df.rename(columns={
            'SquareId': 'grid_id',
            'TimeInterval': 'time_interval',
            'Call_Count': 'call_count',
            'SMS_Count': 'sms_count',
            'Internet_Usage': 'internet_usage'
        })
        return self.df

    def compute_daily_usage(self):
        """Computes total usage per day."""
        if self.df is None:
            raise ValueError("No data loaded.")
        
        daily_usage = self.df.groupby('date')[['call_count', 'sms_count', 'internet_usage']].sum().reset_index()
        return daily_usage

    def compute_kpis(self):
        """Computes KPIs: total usage per region, average usage per hour, peak usage hour."""
        if self.df is None:
            raise ValueError("No data loaded.")
        
        total_usage_region = self.df.groupby('grid_id')[['call_count', 'sms_count', 'internet_usage']].sum().reset_index()
        
        avg_usage_hour = self.df.groupby('hour')[['call_count', 'sms_count', 'internet_usage']].mean().reset_index()
        
        # Peak usage hour based on total internet_usage + calls + sms
        self.df['total_activity'] = self.df['call_count'] + self.df['sms_count'] + self.df['internet_usage']
        hourly_activity = self.df.groupby('hour')['total_activity'].sum().reset_index()
        peak_hour = hourly_activity.loc[hourly_activity['total_activity'].idxmax()]['hour']
        
        return {
            'total_usage_per_region': total_usage_region,
            'average_usage_per_hour': avg_usage_hour,
            'peak_usage_hour': peak_hour
        }
        
    def call_plan_api(self, customer_id: str):
        """Stub for calling an external API for customer plans."""
        # This simulates an API call
        return {
            "customer_id": customer_id,
            "plan_name": "Unlimited 5G",
            "data_limit_gb": 100,
            "status": "Active"
        }

if __name__ == "__main__":
    processor = UsageProcessor()
    # Assuming one file for quick testing
    import os
    landing_files = [f for f in os.listdir('../data/landing') if f.endswith('.csv')]
    if landing_files:
        print(f"Testing UsageProcessor with {landing_files[0]}")
        processor.load_data(f"../data/landing/{landing_files[0]}")
        print("Data loaded. Original shape:", processor.df.shape)
        
        processor.clean_data()
        print("Data cleaned. Cleaned shape:", processor.df.shape)
        
        daily = processor.compute_daily_usage()
        print("Daily usage head:")
        print(daily.head())
        
        kpis = processor.compute_kpis()
        print(f"Peak usage hour: {kpis['peak_usage_hour']}")
