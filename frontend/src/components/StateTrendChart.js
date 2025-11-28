import React from "react";
import { Line } from "react-chartjs-2";

export default function StateTrendChart({ data }) {
  if (!data) return <div>Chargement...</div>;

  const labels = [...new Set(data.map(d => d.year))];
  const maleData = labels.map(y =>
    data.filter(d => d.year === y).reduce((a, c) => a + (c.sex === "Male" ? c.population : 0), 0)
  );
  const femaleData = labels.map(y =>
    data.filter(d => d.year === y).reduce((a, c) => a + (c.sex === "Female" ? c.population : 0), 0)
  );

  const chartData = {
    labels,
    datasets: [
      { label: "Hommes", data: maleData, borderColor: "blue", fill: false },
      { label: "Femmes", data: femaleData, borderColor: "pink", fill: false }
    ]
  };

  return <Line data={chartData} />;
}
