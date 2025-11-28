import React from "react";

export default function StateSelector({ states, selected, onChange }) {
  return (
    <select value={selected} onChange={e => onChange(e.target.value)}>
      <option value="">-- Tous les États --</option>
      {states.map(state => (
        <option key={state} value={state}>
          {state}
        </option>
      ))}
    </select>
  );
}
