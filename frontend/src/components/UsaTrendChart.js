import React from "react";
import { Line } from "react-chartjs-2";

export default function UsaTrendChart({ data }) {
  if (!data) return <div>Chargement...</div>;

  const chartData = {
    labels: [...new Set(data.map(d => d.year))],
    datasets: [
      {
        label: "Population totale",
        data: data.reduce((acc, d) => {
          acc[d.year] = (acc[d.year] || 0) + d.population;
          return acc;
        }, {}),
        fill: false,
        borderColor: "blue"
      }
    ]
  };

  return <Line data={chartData} />;
}
