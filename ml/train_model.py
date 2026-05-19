import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
import joblib
import os

def train():
    features_path = 'C:/Users/Admin/Desktop/Capstone/ml/features.csv'
    if not os.path.exists(features_path):
        print("Features file not found. Run feature_engineering.py first.")
        return
        
    df = pd.read_csv(features_path)
    if df.empty:
        print("No data in features.csv.")
        return
        
    # Prepare X and y
    X = df[['avg_usage', 'growth_rate', 'variability', 'peak_ratio']]
    y = df['risk_label']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Train
    clf = RandomForestClassifier(n_estimators=100, random_state=42)
    clf.fit(X_train, y_train)
    
    # Evaluate
    y_pred = clf.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    report = classification_report(y_test, y_pred, zero_division=0)
    
    print(f"Accuracy: {accuracy:.4f}")
    print("Classification Report:")
    print(report)
    
    # Save Model
    model_path = 'C:/Users/Admin/Desktop/Capstone/ml/model.pkl'
    joblib.dump(clf, model_path)
    print(f"Model saved to {model_path}")

if __name__ == "__main__":
    train()
