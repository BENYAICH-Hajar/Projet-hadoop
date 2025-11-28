const API_BASE = "http://localhost:8000";

export async function fetchTrends(state) {
  const url = state ? `${API_BASE}/processing/trends?state=${state}` : `${API_BASE}/processing/trends`;
  const res = await fetch(url);
  return res.json();
}

export async function fetchTypes(state) {
  const url = state ? `${API_BASE}/processing/education_employment?state=${state}` : `${API_BASE}/processing/education_employment`;
  const res = await fetch(url);
  return res.json();
}

export async function fetchHotspots(state) {
  const url = state ? `${API_BASE}/processing/housing_affordability?state=${state}` : `${API_BASE}/processing/housing_affordability`;
  const res = await fetch(url);
  return res.json();
}

export async function fetchRisk(state) {
  const url = state ? `${API_BASE}/processing/time_risk?state=${state}` : `${API_BASE}/processing/time_risk`;
  const res = await fetch(url);
  return res.json();
}

export async function fetchAnomalies() {
  const res = await fetch(`${API_BASE}/processing/anomalies`);
  return res.json();
}
