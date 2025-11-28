import React, { useEffect, useState } from "react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid } from "recharts";

// Composant pour afficher les anomalies dans un tableau
function AnomaliesTable({ data }) {
  if (!data || data.length === 0) return <div>Chargement...</div>;

  return (
    <table border="1" style={{ borderCollapse: "collapse", marginTop: "20px" }}>
      <thead>
        <tr>
          {Object.keys(data[0]).map((col) => (
            <th key={col} style={{ padding: "8px" }}>{col}</th>
          ))}
        </tr>
      </thead>
      <tbody>
        {data.map((row, i) => (
          <tr key={i}>
            {Object.values(row).map((v, j) => (
              <td key={j} style={{ padding: "8px" }}>{v}</td>
            ))}
          </tr>
        ))}
      </tbody>
    </table>
  );
}

// Page principale pour anomalies
export default function AnomaliesPage() {
  const [data, setData] = useState([]);

  useEffect(() => {
    fetch("http://127.0.0.1:8000/processing/anomalies")
      .then((res) => res.json())
      .then((json) => {
        console.log("Anomalies data:", json); // Debug pour vérifier le format
        setData(json);
      })
      .catch((err) => console.error("Erreur fetch anomalies:", err));
  }, []);

  return (
    <div style={{ padding: "20px" }}>
      <h2>Anomalies</h2>

      {/* Graphique */}
      {data.length > 0 ? (
        <BarChart width={700} height={300} data={data} style={{ marginTop: "20px" }}>
          <XAxis dataKey="State" />
          <YAxis />
          <Tooltip />
          <CartesianGrid stroke="#eee" strokeDasharray="5 5" />
          <Bar dataKey="anomaly" fill="#8884d8" />
        </BarChart>
      ) : (
        <div>Chargement du graphique...</div>
      )}

      {/* Tableau */}
      <AnomaliesTable data={data} />
    </div>
  );
}
 