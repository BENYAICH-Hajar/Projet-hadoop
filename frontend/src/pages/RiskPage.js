import React, { useEffect, useState } from "react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid, ResponsiveContainer, Legend } from "recharts";

function RiskPage() {
  const [data, setData] = useState([]);

  useEffect(() => {
    fetch("http://127.0.0.1:8000/processing/time_risk")
      .then((res) => res.json())
      .then((json) => {
        const payload = Array.isArray(json) ? json : (json.value || json);
        const parseNum = (v) => {
          const s = String(v ?? '').replace(/[^0-9.-]/g, '');
          const n = Number(s);
          return Number.isFinite(n) ? n : 0;
        };
        const mapped = payload.map(item => ({ ...item, RiskScore: parseNum(item.RiskScore) }));
        setData(mapped.sort((a, b) => b.RiskScore - a.RiskScore));
      })
      .catch((err) => console.error('Erreur fetch time_risk:', err));
  }, []);

  const fmt = (v) => (v ? Number(v).toFixed(2) : v);

  return (
    <div style={{ width: '100%', height: 380 }}>
      <h2>Time Risk by State</h2>
      <ResponsiveContainer>
        <BarChart data={data} margin={{ top: 10, right: 20, left: 20, bottom: 70 }}>
          <XAxis dataKey="State" angle={-45} textAnchor="end" interval={0} height={80} />
          <YAxis tickFormatter={fmt} />
          <Tooltip formatter={(v) => fmt(v)} />
          <Legend />
          <CartesianGrid stroke="#eee" strokeDasharray="5 5" />
          <Bar dataKey="RiskScore" name="Risk Score" fill="#d62728" animationDuration={800} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

export default RiskPage;
