import React, { useEffect, useState } from 'react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid, ResponsiveContainer, Legend } from 'recharts';

function PopulationTrends() {
  const [data, setData] = useState([]);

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
        const mapped = payload.map(item => ({
          ...item,
          population_sex: parseNum(item.population_sex)
        }));
        setData(mapped);
      })
      .catch(err => console.error('Erreur fetch trends:', err));
  }, []);

  const formatNumber = (v) => (v ? Number(v).toLocaleString() : v);

  return (
    <div style={{ width: '100%', height: 420 }}>
      <h2>Population by State</h2>
      <ResponsiveContainer>
        <BarChart data={data} margin={{ top: 20, right: 20, left: 20, bottom: 70 }}>
          <XAxis dataKey="State" angle={-45} textAnchor="end" interval={0} height={80} />
          <YAxis tickFormatter={formatNumber} />
          <Tooltip formatter={(value) => formatNumber(value)} />
          <Legend />
          <CartesianGrid stroke="#eee" strokeDasharray="5 5" />
          <Bar dataKey="population_sex" name="Population" fill="#4c78a8" animationDuration={800} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

export default PopulationTrends;
