import React from "react";
import { Bar } from "react-chartjs-2";

export default function TimeRiskChart({ data }) {
  if (!data) return <div>Chargement...</div>;

  const chartData = {
    labels: data.map(d => d.county),
    datasets: [
      {
        label: "Risk Score",
        data: data.map(d => d.risk_score),
        backgroundColor: "orange"
      }
    ]
  };

  return <Bar data={chartData} />;
}
