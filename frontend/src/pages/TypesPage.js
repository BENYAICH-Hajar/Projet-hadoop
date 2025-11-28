import React, { useEffect, useState } from "react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid, ResponsiveContainer, Legend, Cell } from "recharts";

function TypesPage() {
  const [data, setData] = useState([]);

  useEffect(() => {
    fetch("http://127.0.0.1:8000/processing/education_employment")
      .then((res) => res.json())
      .then((json) => {
        const payload = Array.isArray(json) ? json : (json.value || json);
        const parseNum = (v) => {
          const s = String(v ?? '').replace(/[^0-9.-]/g, '');
          const n = Number(s);
          return Number.isFinite(n) ? n : 0;
        };
        const mapped = payload.map((item, idx) => ({ 
          ...item, 
          EmploymentRate: parseNum(item.EmploymentRate),
          id: idx
        }));
        setData(mapped.sort((a, b) => b.EmploymentRate - a.EmploymentRate));
      })
      .catch((err) => console.error('Erreur fetch education_employment:', err));
  }, []);

  const colors = ['#17becf', '#1f77b4', '#ff7f0e', '#2ca02c', '#d62728'];

  return (
    <div style={{ width: '100%', height: 450 }}>
      <h2>Education Level vs Employment Rate</h2>
      {data.length === 0 ? (
        <div style={{ padding: 20, color: '#666' }}>Chargement des données...</div>
      ) : (
        <>
          <ResponsiveContainer width="100%" height={320}>
            <BarChart data={data} margin={{ top: 10, right: 20, left: 20, bottom: 120 }}>
              <XAxis dataKey="EducationLevel" angle={-60} textAnchor="end" interval={0} height={100} />
              <YAxis tickFormatter={(v) => (v ? (v*100).toFixed(0) + '%' : '0%')} domain={[0, 1]} />
              <Tooltip formatter={(v) => (v ? (v*100).toFixed(2) + '%' : '0%')} />
              <Legend />
              <CartesianGrid stroke="#eee" strokeDasharray="5 5" />
              <Bar dataKey="EmploymentRate" name="Employment Rate" radius={[8, 8, 0, 0]}>
                {data.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={colors[index % colors.length]} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>

          <div style={{ padding: '10px 0', fontSize: '12px', color: '#666' }}>
            <strong>Données actuelles:</strong> {data.length} catégorie(s) d'éducation trouvée(s)
          </div>
        </>
      )}
    </div>
  );
}

export default TypesPage;
