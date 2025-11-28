import React from "react";
import PopulationTrends from "../PopulationTrends";

export default function CensusDashboard() {
  return (
    <div style={{ padding: 16 }}>
      <h2>Dashboard</h2>
      <p>Vue d'ensemble rapide des tendances de population par État.</p>
      <PopulationTrends />
    </div>
  );
}
