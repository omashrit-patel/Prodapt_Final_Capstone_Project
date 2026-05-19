import React, { useState } from 'react';
import { getRegionUsage } from '../api';
import { Bar } from 'react-chartjs-2';
import { Chart as ChartJS, CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend } from 'chart.js';

ChartJS.register(CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend);

function RegionExplorer() {
  const [region, setRegion] = useState('');
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSearch = () => {
    if (!region) return;
    setLoading(true);
    setError('');
    getRegionUsage(region)
      .then(res => {
        setData(res.data);
        setLoading(false);
      })
      .catch(err => {
        setError('Region not found or error loading data.');
        setData(null);
        setLoading(false);
      });
  };

  const chartData = data ? {
    labels: data.hourly_distribution.map(d => `${d.hour}:00`),
    datasets: [
      {
        label: 'Calls',
        data: data.hourly_distribution.map(d => d.calls),
        backgroundColor: 'rgba(53, 162, 235, 0.5)',
      },
      {
        label: 'Internet (MB)',
        data: data.hourly_distribution.map(d => d.internet_mb),
        backgroundColor: 'rgba(255, 99, 132, 0.5)',
      }
    ]
  } : null;

  return (
    <div className="page-container fade-in">
      <h1>Region Explorer</h1>
      <div className="search-bar">
        <input 
          type="text" 
          placeholder="Enter region (e.g. North-1)" 
          value={region} 
          onChange={e => setRegion(e.target.value)} 
          onKeyDown={e => e.key === 'Enter' && handleSearch()}
        />
        <button onClick={handleSearch} className="btn-primary">Search</button>
      </div>
      
      {loading && <div>Loading...</div>}
      {error && <div className="error">{error}</div>}
      
      {data && (
        <div className="chart-container glass">
          <h3>Hourly Usage Distribution</h3>
          <Bar data={chartData} options={{ responsive: true, maintainAspectRatio: false }} />
        </div>
      )}
    </div>
  );
}

export default RegionExplorer;
