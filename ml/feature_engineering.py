import sqlite3
import pandas as pd
import numpy as np

DB_PATH = 'C:/Users/Admin/Desktop/Capstone/warehouse/telecom.db'

def extract_features():
    conn = sqlite3.connect(DB_PATH)
    
    # We want features per region. In a real scenario, this would be computed over a rolling window.
    # For this capstone, we compute it per region across all available data.
    
    query = """
        SELECT r.region_name, t.date, t.hour, SUM(f.call_count + f.sms_count + f.internet_mb) as total_usage
        FROM fact_usage f 
        JOIN dim_region r ON f.region_id = r.region_id
        JOIN dim_time t ON f.time_id = t.time_id
        GROUP BY r.region_name, t.date, t.hour
    """
    
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    if df.empty:
        print("No data available for feature engineering.")
        return pd.DataFrame()
        
    features = []
    
    for region, group in df.groupby('region_name'):
        avg_usage = group['total_usage'].mean()
        variability = group['total_usage'].std()
        
        # Growth rate (last day vs first day daily sum)
        daily = group.groupby('date')['total_usage'].sum().sort_index()
        if len(daily) > 1:
            growth_rate = (daily.iloc[-1] - daily.iloc[0]) / daily.iloc[0]
        else:
            growth_rate = 0.0
            
        # Peak ratio
        hourly_avg = group.groupby('hour')['total_usage'].mean()
        peak_ratio = hourly_avg.max() / avg_usage if avg_usage > 0 else 0.0
        
        # Synthetic Risk Label (since dataset has no labels, per instructions)
        # Rule: Usage > 90th percentile = HIGH, > 75th percentile = MEDIUM, else LOW
        
        features.append({
            'region': region,
            'avg_usage': avg_usage,
            'growth_rate': growth_rate,
            'variability': variability,
            'peak_ratio': peak_ratio
        })
        
    features_df = pd.DataFrame(features)
    
    # Generate labels based on the rule
    if not features_df.empty:
        p90 = features_df['avg_usage'].quantile(0.90)
        p75 = features_df['avg_usage'].quantile(0.75)
        
        def assign_label(val):
            if val >= p90:
                return 'HIGH'
            elif val >= p75:
                return 'MEDIUM'
            else:
                return 'LOW'
                
        features_df['risk_label'] = features_df['avg_usage'].apply(assign_label)
        
    print(f"Generated features for {len(features_df)} regions.")
    return features_df

if __name__ == "__main__":
    df = extract_features()
    df.to_csv('C:/Users/Admin/Desktop/Capstone/ml/features.csv', index=False)
    print(df.head())
