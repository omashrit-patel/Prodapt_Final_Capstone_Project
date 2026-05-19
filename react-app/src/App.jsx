import React from 'react';
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import Dashboard from './components/Dashboard';
import RegionExplorer from './components/RegionExplorer';
import PeakTraffic from './components/PeakTraffic';
import RiskPrediction from './components/RiskPrediction';
import './index.css';

function App() {
  return (
    <Router>
      <div className="app-container">
        <nav className="sidebar">
          <h2>Telecom Network Intelligence</h2>
          <ul>
            <li><Link to="/">Dashboard</Link></li>
            <li><Link to="/region">Region Explorer</Link></li>
            <li><Link to="/peak">Peak Traffic</Link></li>
            <li><Link to="/predict">Risk Prediction</Link></li>
          </ul>
        </nav>
        <main className="content">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/region" element={<RegionExplorer />} />
            <Route path="/peak" element={<PeakTraffic />} />
            <Route path="/predict" element={<RiskPrediction />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App;
