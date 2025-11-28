import React, { useState, useMemo } from "react";
import { ComposableMap, Geographies, Geography } from "react-simple-maps";
import MapPopup from "./MapPopup";

// choose counties topojson when county data exists
const statesGeoUrl = "https://cdn.jsdelivr.net/npm/us-atlas@3/states-10m.json";
const countiesGeoUrl = "https://cdn.jsdelivr.net/npm/us-atlas@3/counties-10m.json";

const palette = [
  '#1f77b4','#ff7f0e','#2ca02c','#d62728','#9467bd','#8c564b','#e377c2','#7f7f7f','#bcbd22','#17becf',
  '#393b79','#5254a3','#6b6ecf','#9c9ede','#637939','#8ca252','#b5cf6b','#cedb9c','#8c6d31','#bd9e39'
];

function colorForCategory(name) {
  if (!name) return '#eee';
  let h = 0;
  for (let i = 0; i < name.length; i++) {
    h = (h * 31 + name.charCodeAt(i)) >>> 0;
  }
  return palette[h % palette.length];
}

export default function StateChoropleth({ data = [] }) {
  const [selected, setSelected] = useState(null);

  const hasCounty = useMemo(() => {
    return (data || []).some(d => d.County && String(d.County).trim().length > 0);
  }, [data]);

  // normalization function for keys
  const normalize = (s) => {
    if (!s) return '';
    return String(s).normalize('NFD').replace(/\p{Diacritic}/gu, '').replace(/[^a-z0-9\s]/gi, ' ').trim().toLowerCase().replace(/\s+/g, ' ');
  };

  // Build lookup maps and sets for matching: by County|State, by County name, and by State
  const { byCounty, byCountyName, byState, matchedCountyKeys, matchedCountyNames, matchedStateKeys } = useMemo(() => {
    const bc = {};
    const bcn = {};
    const bs = {};
    const mck = new Set();
    const mcn = new Set();
    const msk = new Set();
    (data || []).forEach((d) => {
      const cNorm = d.County ? normalize(d.County) : null;
      const sNorm = d.State ? normalize(d.State) : null;
      if (cNorm && sNorm) {
        const key = `${cNorm}|${sNorm}`;
        bc[key] = d;
        mck.add(key);
      }
      if (cNorm) {
        // store first occurrence by county name
        if (!bcn[cNorm]) bcn[cNorm] = d;
        mcn.add(cNorm);
      }
      if (sNorm) {
        if (!bs[sNorm]) bs[sNorm] = d;
        msk.add(sNorm);
      }
    });
    return { byCounty: bc, byCountyName: bcn, byState: bs, matchedCountyKeys: mck, matchedCountyNames: mcn, matchedStateKeys: msk };
  }, [data]);

  const geoUrl = hasCounty ? countiesGeoUrl : statesGeoUrl;

  const handleClick = (geo) => {
    if (!geo || !geo.properties) return;
    const countyName = geo.properties && (geo.properties.name || geo.properties.NAME);
    const stateName = geo.properties && (geo.properties.state || geo.properties.STATE || geo.properties.STATE_NAME || geo.properties.NAME);
    const key = countyName && stateName ? `${normalize(countyName)}|${normalize(stateName)}` : null;
    let match = null;
    if (key && byCounty[key]) match = byCounty[key];
    else if (countyName && byCountyName[normalize(countyName)]) match = byCountyName[normalize(countyName)];
    else if (stateName && byState[normalize(stateName)]) match = byState[normalize(stateName)];
    const displayName = hasCounty ? (countyName || geo.properties.name) : (geo.properties && (geo.properties.name || geo.properties.STATE || geo.properties.NAME));
    setSelected({ geo, data: match, name: displayName });
  };

  return (
    <div style={{ width: '100%', maxWidth: 1100 }}>
      <ComposableMap projection="geoAlbersUsa" width={980} height={600} style={{ width: '100%', height: 'auto' }}>
        <Geographies geography={geoUrl}>
          {({ geographies }) => (
            geographies.map((geo) => {
              const countyName = geo.properties && (geo.properties.name || geo.properties.NAME);
              const stateName = geo.properties && (geo.properties.state || geo.properties.STATE || geo.properties.STATE_NAME || geo.properties.NAME);
              const key = countyName && stateName ? `${normalize(countyName)}|${normalize(stateName)}` : null;

              const cNorm = countyName ? normalize(countyName) : null;
              const sNorm = stateName ? normalize(stateName) : null;
              const keyNorm = (cNorm && sNorm) ? `${cNorm}|${sNorm}` : null;

              // is it matched either by County|State, by County name, or by State?
              const isMatched = (keyNorm && matchedCountyKeys.has(keyNorm)) || (cNorm && matchedCountyNames.has(cNorm)) || (sNorm && matchedStateKeys.has(sNorm));

              // Only render geographies that are matched in the dataset.
              if (!isMatched) return null;

              // determine fill for matched geography (prefer county match then state)
              const d = (keyNorm && byCounty[keyNorm]) || (cNorm && byCountyName[cNorm]) || (sNorm && byState[sNorm]);
              const fill = d ? colorForCategory((d.County || d.State) + '') : colorForCategory(countyName || stateName || geo.id);

              return (
                <Geography
                  key={geo.rsmKey}
                  geography={geo}
                  onClick={() => handleClick(geo)}
                  style={{
                    default: { fill, outline: 'none', stroke: '#999', strokeWidth: 0.2, opacity: 1 },
                    hover: { fill: '#ffd54f', outline: 'none' },
                    pressed: { fill: '#ff7043', outline: 'none' }
                  }}
                />
              );
            })
          )}
        </Geographies>
      </ComposableMap>

      {selected && (
        <MapPopup
          name={selected.name}
          data={selected.data}
          onClose={() => setSelected(null)}
        />
      )}
    </div>
  );
}
