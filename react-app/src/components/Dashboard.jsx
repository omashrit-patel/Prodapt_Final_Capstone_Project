import React, { useEffect, useState } from 'react';
import { getSummary } from '../api';

function Dashboard() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getSummary()
      .then(res => {
        setData(res.data);
        setLoading(false);
      })
      .catch(err => {
        console.error(err);
        setLoading(false);
      });
  }, []);

  if (loading) return <div>Loading dashboard...</div>;
  if (!data) return <div>Error loading data.</div>;

  return (
    <div className="page-container fade-in">
      <h1>Network Usage Dashboard</h1>
      <div className="kpi-grid">
        <div className="kpi-card glass">
          <h3>Total Calls</h3>
          <p className="kpi-value">{data.total_calls.toLocaleString()}</p>
        </div>
        <div className="kpi-card glass">
          <h3>Total SMS</h3>
          <p className="kpi-value">{data.total_sms.toLocaleString()}</p>
        </div>
        <div className="kpi-card glass">
          <h3>Internet (MB)</h3>
          <p className="kpi-value">{data.total_internet_mb.toLocaleString(undefined, {maximumFractionDigits: 2})}</p>
        </div>
        <div className="kpi-card glass highlight">
          <h3>Peak Hour</h3>
          <p className="kpi-value">{data.peak_hour}:00</p>
        </div>
        <div className="kpi-card glass highlight">
          <h3>Busiest Region</h3>
          <p className="kpi-value">{data.busiest_region}</p>
        </div>
      </div>
    </div>
  );
}

export default Dashboard;
