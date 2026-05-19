import pandas as pd
import os
from predict import predict_usage_risk

def batch_score():
    features_path = 'C:/Users/Admin/Desktop/Capstone/ml/features.csv'
    if not os.path.exists(features_path):
        print("Features file not found.")
        return
        
    df = pd.read_csv(features_path)
    if df.empty:
        print("No data in features.csv.")
        return
        
    results = []
    
    for idx, row in df.iterrows():
        # Build features dict for predict_usage_risk
        features = {
            'avg_usage': row['avg_usage'],
            'growth_rate': row['growth_rate'],
            'variability': row['variability'],
            'peak_ratio': row['peak_ratio']
        }
        
        # Predict
        pred_res = predict_usage_risk(features)
        
        # Append to row
        res_row = row.to_dict()
        res_row['predicted_risk'] = pred_res['congestion_risk']
        res_row['anomaly_flag'] = pred_res['anomaly_flag']
        res_row['prediction_score'] = pred_res['score']
        
        results.append(res_row)
        
    res_df = pd.DataFrame(results)
    output_path = 'C:/Users/Admin/Desktop/Capstone/ml/batch_predictions.csv'
    res_df.to_csv(output_path, index=False)
    print(f"Batch predictions saved to {output_path}")

if __name__ == "__main__":
    batch_score()
