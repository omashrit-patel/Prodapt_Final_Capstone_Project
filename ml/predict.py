import joblib
import pandas as pd
import os

# Load model globally so it's loaded once in FastAPI
MODEL_PATH = 'C:/Users/Admin/Desktop/Capstone/ml/model.pkl'

_model = None

def get_model():
    global _model
    if _model is None:
        if os.path.exists(MODEL_PATH):
            _model = joblib.load(MODEL_PATH)
        else:
            print("Warning: model.pkl not found. Predictions will be mock values.")
    return _model

def predict_usage_risk(features: dict) -> dict:
    model = get_model()
    
    # Extract features matching training
    # Expected order: avg_usage, growth_rate, variability, peak_ratio
    # Since peak_ratio is not in the request, we'll estimate it
    # For a real implementation, peak_ratio should be passed or queried
    avg_usage = features.get('avg_usage', 0)
    growth_rate = features.get('growth_rate', 0)
    variability = features.get('variability', 0)
    peak_ratio = features.get('peak_ratio', 1.5) # Default assumption
    
    anomaly_flag = False
    
    if model:
        X = pd.DataFrame([[avg_usage, growth_rate, variability, peak_ratio]], 
                         columns=['avg_usage', 'growth_rate', 'variability', 'peak_ratio'])
        
        # Determine anomaly flag: arbitrary rule for demo
        # If variability > 50% of avg_usage, flag as anomaly
        if avg_usage > 0 and (variability / avg_usage) > 0.5:
            anomaly_flag = True
            
        prediction = model.predict(X)[0]
        # Get probability of predicted class
        probs = model.predict_proba(X)[0]
        score = float(max(probs))
        
        return {
            "congestion_risk": prediction,
            "anomaly_flag": anomaly_flag,
            "score": score
        }
    else:
        # Fallback if no model
        return {
            "congestion_risk": "HIGH" if avg_usage > 1000 else "LOW",
            "anomaly_flag": variability > 500,
            "score": 0.85
        }
