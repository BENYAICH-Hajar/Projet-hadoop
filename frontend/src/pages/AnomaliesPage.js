import React, { useEffect, useState } from "react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid, ResponsiveContainer, Cell } from "recharts";

function AnomaliesPage() {
  const [data, setData] = useState([]);

  useEffect(() => {
    fetch("http://127.0.0.1:8000/processing/anomalies")
      .then((res) => res.json())
      .then((json) => {
        // Some environments (PowerShell Invoke-RestMethod) may wrap arrays.
        const payload = Array.isArray(json) ? json : json.value || json;
        const parseNum = (v) => {
          const s = String(v ?? '').replace(/[^0-9.-]/g, '');
          const n = Number(s);
          return Number.isFinite(n) ? n : 0;
        };
        const mapped = payload.map(item => ({ ...item, anomaly: parseNum(item.anomaly) }));
        console.log("Anomalies payload:", mapped);
        setData(mapped);
      })
      .catch((err) => console.error("Erreur fetch anomalies:", err));
  }, []);

  // sort by absolute anomaly for visual priority
  const sorted = [...data].sort((a, b) => Math.abs(b.anomaly) - Math.abs(a.anomaly));

  return (
    <div style={{ padding: 16, width: '100%', height: 480 }}>
      <h2>Anomalies par État</h2>

      {data.length === 0 ? (
        <div>Chargement du graphique...</div>
      ) : (
        <>
          <ResponsiveContainer width="100%" height={360}>
            <BarChart data={sorted} margin={{ top: 10, right: 20, left: 20, bottom: 120 }}>
              <XAxis dataKey="State" angle={-60} textAnchor="end" interval={0} height={100} />
              <YAxis tickFormatter={(v) => Number(v).toLocaleString()} />
              <Tooltip formatter={(v) => Number(v).toLocaleString()} />
              <CartesianGrid stroke="#eee" strokeDasharray="5 5" />
              <Bar dataKey="anomaly">
                {sorted.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.anomaly >= 0 ? '#d62728' : '#1f77b4'} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>

          <table border="1" style={{ borderCollapse: "collapse", marginTop: 20 }}>
            <thead>
              <tr>
                <th style={{ padding: 8 }}>State</th>
                <th style={{ padding: 8 }}>Anomaly</th>
              </tr>
            </thead>
            <tbody>
              {sorted.map((row, i) => (
                <tr key={i}>
                  <td style={{ padding: 8 }}>{row.State}</td>
                  <td style={{ padding: 8 }}>{Number(row.anomaly).toLocaleString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </>
      )}
    </div>
  );
}

export default AnomaliesPage;
