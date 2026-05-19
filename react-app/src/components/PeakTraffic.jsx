import React, { useEffect, useState } from 'react';
import { getPeakTraffic } from '../api';

function PeakTraffic() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getPeakTraffic()
      .then(res => {
        setData(res.data);
        setLoading(false);
      })
      .catch(err => {
        console.error(err);
        setLoading(false);
      });
  }, []);

  if (loading) return <div>Loading peak traffic...</div>;
  if (!data) return <div>Error loading data.</div>;

  return (
    <div className="page-container fade-in">
      <h1>Peak Traffic Analysis</h1>
      <div className="split-view">
        <div className="list-card glass">
          <h3>Top 5 Peak Hours</h3>
          <ul>
            {data.top_hours.map((item, idx) => (
              <li key={idx}>
                <span className="label">{item.hour}:00</span>
                <span className="value">{item.total_usage.toLocaleString(undefined, {maximumFractionDigits: 0})} units</span>
              </li>
            ))}
          </ul>
        </div>
        <div className="list-card glass">
          <h3>Top 5 Busiest Regions</h3>
          <ul>
            {data.top_regions.map((item, idx) => (
              <li key={idx}>
                <span className="label">{item.region}</span>
                <span className="value">{item.total_usage.toLocaleString(undefined, {maximumFractionDigits: 0})} units</span>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}

export default PeakTraffic;
