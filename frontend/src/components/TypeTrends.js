import React from "react";

export default function TypeTrends({ data }) {
  if (!data) return <div>Chargement...</div>;

  return (
    <table border="1">
      <thead>
        <tr>
          <th>Niveau éducation</th>
          <th>Taux emploi</th>
          <th>Taux chômage</th>
          <th>Revenu médian</th>
        </tr>
      </thead>
      <tbody>
        {data.map((row, i) => (
          <tr key={i}>
            <td>{row.education_level}</td>
            <td>{row.employment_rate.toFixed(2)}</td>
            <td>{row.unemployment_rate.toFixed(2)}</td>
            <td>{row.median_income.toFixed(2)}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
