import React, { useEffect, useState } from "react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid, ResponsiveContainer } from 'recharts';

function TrendChart() {
  const [trendData, setTrendData] = useState([]);

  useEffect(() => {
    fetch("http://127.0.0.1:8000/processing/trends")
      .then(res => res.json())
      .then(json => {
        const payload = Array.isArray(json) ? json : (json.value || json);
        const parseNum = (v) => {
          const s = String(v ?? '').replace(/[^0-9.-]/g, '');
          const n = Number(s);
          return Number.isFinite(n) ? n : 0;
        };
        const mapped = payload.map(item => ({ ...item, population_sex: parseNum(item.population_sex) }));
        setTrendData(mapped);
      })
      .catch(err => console.error(err));
  }, []);

  if (!trendData.length) return <div>Loading chart...</div>;

  const sorted = [...trendData].sort((a,b) => b.population_sex - a.population_sex);

  return (
    <div style={{ width: '100%', height: 360 }}>
      <h3>Top states by population</h3>
      <ResponsiveContainer>
        <BarChart data={sorted} margin={{ top: 10, right: 20, left: 20, bottom: 80 }}>
          <XAxis dataKey="State" angle={-60} textAnchor="end" interval={0} height={100} />
          <YAxis />
          <Tooltip formatter={(v) => v ? Number(v).toLocaleString() : v} />
          <CartesianGrid stroke="#eee" strokeDasharray="5 5" />
          <Bar dataKey="population_sex" fill="#6baed6" />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

export default TrendChart;
