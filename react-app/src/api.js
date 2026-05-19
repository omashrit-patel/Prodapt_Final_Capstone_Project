import axios from 'axios';

const API_BASE = import.meta.env.REACT_APP_API_BASE || 'http://localhost:8000';

export const getSummary = () => axios.get(`${API_BASE}/usage/summary`);
export const getRegionUsage = (region) => axios.get(`${API_BASE}/usage/region/${region}`);
export const getPeakTraffic = () => axios.get(`${API_BASE}/usage/peak`);
export const predictRisk = (data) => axios.post(`${API_BASE}/predict-usage-risk`, data);
