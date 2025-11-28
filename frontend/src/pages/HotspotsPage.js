import React, { useEffect, useState } from "react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid, ResponsiveContainer, Legend } from "recharts";
import StateChoropleth from "../components/StateChoropleth";

function HotspotsPage() {
  const [data, setData] = useState([]);
  const [counties, setCounties] = useState([]);

  useEffect(() => {
    fetch("http://127.0.0.1:8000/processing/housing_affordability")
      .then((res) => res.json())
      .then((json) => {
        const payload = Array.isArray(json) ? json : (json.value || json);
        const parseNum = (v) => {
          const s = String(v ?? '').replace(/[^0-9.-]/g, '');
          const n = Number(s);
          return Number.isFinite(n) ? n : 0;
        };
        const mapped = payload.map(item => ({
          ...item,
          Income: parseNum(item.Income),
          HousingCost: parseNum(item.HousingCost),
          housing_income_ratio: (parseNum(item.Income) !== 0) ? parseNum(item.HousingCost) / parseNum(item.Income) : 0
        }));
        // sort descending by ratio for nicer visualization
        mapped.sort((a, b) => b.housing_income_ratio - a.housing_income_ratio);
        setData(mapped);
      })
      .catch((err) => console.error('Erreur fetch housing:', err));
  }, []);

  // fetch counties for the map (categorical coloring per county)
  useEffect(() => {
    fetch("http://127.0.0.1:8000/processing/counties?top=8000")
      .then((res) => res.json())
      .then((json) => {
        const payload = Array.isArray(json) ? json : (json.value || json);
        setCounties(payload || []);
      })
      .catch((err) => console.error('Erreur fetch counties:', err));
  }, []);

  const pct = (v) => (v ? (v * 100).toFixed(1) + '%' : '0%');

  return (
    <div style={{ width: '100%' }}>
      <h2>Housing Affordability (HousingCost / Income)</h2>

      <div style={{ marginBottom: 18 }}>
        <StateChoropleth data={counties} />
      </div>
      <ResponsiveContainer>
        <BarChart data={data} margin={{ top: 10, right: 20, left: 20, bottom: 120 }}>
          <XAxis dataKey="State" angle={-60} textAnchor="end" interval={0} height={100} />
          <YAxis tickFormatter={(v) => (v ? (v*100).toFixed(0) + '%' : '0%')} />
          <Tooltip formatter={(value) => value ? (value*100).toFixed(2) + '%' : '0%'} />
          <Legend />
          <CartesianGrid stroke="#f5f5f5" />
          <Bar dataKey="housing_income_ratio" name="Housing/Income" fill="#ff7f0e" animationDuration={800} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

export default HotspotsPage;
