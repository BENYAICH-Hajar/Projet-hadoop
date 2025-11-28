import React from "react";
import EvolutionPage from "./pages/EvolutionPage";
import TypesPage from "./pages/TypesPage";
import HotspotsPage from "./pages/HotspotsPage";
import RiskPage from "./pages/RiskPage";
import AnomaliesPage from "./pages/AnomaliesPage";
import TrendChart from './TrendChart';
import CensusDashboard from "./components/CensusDashboard";

function App() {
  return (
    <div className="App">
      <h1>US Census Dashboard</h1>

      {/* Tableau de bord */}
      <CensusDashboard />

      {/* Graphique de tendance */}
      <TrendChart />

      {/* Les autres pages */}
      <EvolutionPage />
      <TypesPage />
      <HotspotsPage />
      <RiskPage />
      <AnomaliesPage />
    </div>
  );
}

export default App;
