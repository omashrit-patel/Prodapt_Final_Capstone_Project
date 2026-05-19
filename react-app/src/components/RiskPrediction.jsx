import React, { useState } from 'react';
import { predictRisk } from '../api';

function RiskPrediction() {
  const [form, setForm] = useState({
    region: 'Central-1',
    avg_usage: 1200,
    growth_rate: 0.15,
    variability: 300
  });
  
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleChange = (e) => {
    setForm({...form, [e.target.name]: e.target.value});
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    setLoading(true);
    predictRisk({
      region: form.region,
      avg_usage: parseFloat(form.avg_usage),
      growth_rate: parseFloat(form.growth_rate),
      variability: parseFloat(form.variability)
    }).then(res => {
      setResult(res.data);
      setLoading(false);
    }).catch(err => {
      console.error(err);
      setLoading(false);
    });
  };

  return (
    <div className="page-container fade-in">
      <h1>Congestion Risk Prediction</h1>
      <div className="prediction-layout">
        <div className="form-card glass">
          <form onSubmit={handleSubmit}>
            <div className="form-group">
              <label>Region Name</label>
              <input type="text" name="region" value={form.region} onChange={handleChange} required />
            </div>
            <div className="form-group">
              <label>Average Usage</label>
              <input type="number" name="avg_usage" value={form.avg_usage} onChange={handleChange} required step="0.01" />
            </div>
            <div className="form-group">
              <label>Growth Rate (e.g. 0.15 for 15%)</label>
              <input type="number" name="growth_rate" value={form.growth_rate} onChange={handleChange} required step="0.01" />
            </div>
            <div className="form-group">
              <label>Variability (Std Dev)</label>
              <input type="number" name="variability" value={form.variability} onChange={handleChange} required step="0.01" />
            </div>
            <button type="submit" className="btn-primary" disabled={loading}>
              {loading ? 'Predicting...' : 'Run Prediction'}
            </button>
          </form>
        </div>
        
        {result && (
          <div className="result-card glass">
            <h2>Prediction Result</h2>
            <div className={`risk-badge risk-${result.congestion_risk.toLowerCase()}`}>
              {result.congestion_risk} RISK
            </div>
            {result.anomaly_flag && (
              <div className="anomaly-alert">⚠️ Anomaly Detected</div>
            )}
            <p className="score-text">Confidence Score: {(result.score * 100).toFixed(1)}%</p>
          </div>
        )}
      </div>
    </div>
  );
}

export default RiskPrediction;
