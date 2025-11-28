import React, { useEffect, useState } from "react";

export default function MapPopup({ name, data, onClose }) {
  const style = {
    position: 'fixed',
    right: 18,
    top: 72,
    zIndex: 60,
    background: 'white',
    border: '1px solid #ddd',
    borderRadius: 6,
    boxShadow: '0 6px 20px rgba(0,0,0,0.12)',
    padding: 10,
    width: 340,
    maxWidth: '40vw',
    maxHeight: '60vh',
    overflow: 'auto'
  };

  const [counties, setCounties] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const fmt = (v) => {
    if (v == null) return '-';
    const n = Number(v);
    if (Number.isFinite(n)) return n.toLocaleString();
    return String(v);
  };

  useEffect(() => {
    if (!name) return;
    setLoading(true);
    setError(null);
    setCounties(null);

    // If we have a data object with a State field (clicked county), prefer that for the state query
    const stateToQuery = (data && data.State) ? String(data.State) : name;
    const url = `http://127.0.0.1:8000/processing/state/${encodeURIComponent(stateToQuery)}?top=50`;
    fetch(url)
      .then((r) => {
        if (!r.ok) {
          const e = new Error(`Status ${r.status}`);
          e.status = r.status;
          throw e;
        }
        return r.json();
      })
      .then((json) => {
        setCounties(Array.isArray(json) ? json : (json.value || json));
      })
      .catch(async (err) => {
        // If 404, try to find the state by querying /processing/counties and matching the county name
        if (err && err.status === 404) {
          try {
            const allResp = await fetch('http://127.0.0.1:8000/processing/counties?top=10000');
            if (!allResp.ok) throw new Error(`counties status ${allResp.status}`);
            const all = await allResp.json();
            const list = Array.isArray(all) ? all : (all.value || all);
            const normalize = (s) => {
              if (!s) return '';
              // remove accents
              let t = String(s).normalize('NFD').replace(/\p{Diacritic}/gu, '');
              // remove common suffixes like 'county', 'parish', 'borough', 'municipality'
              t = t.replace(/\b(county|parish|borough|municipality)\b/gi, '');
              // remove non-alphanum
              t = t.replace(/[^a-z0-9\s]/gi, ' ');
              return t.trim().toLowerCase().replace(/\s+/g, ' ');
            };

            const target = normalize(name);
            // try exact normalized match, then contains, then token overlap
            let found = list.find(c => normalize(c.County) === target);
            if (!found) found = list.find(c => normalize(c.County).includes(target) || target.includes(normalize(c.County)));
            if (!found) {
              const targetTokens = new Set(target.split(' '));
              found = list.find(c => {
                const toks = normalize(c.County).split(' ');
                const common = toks.filter(t => targetTokens.has(t));
                return common.length >= 1;
              });
            }
            if (found) {
              if (found.State) {
                const stateName = String(found.State);
                const url2 = `http://127.0.0.1:8000/processing/state/${encodeURIComponent(stateName)}?top=50`;
                const resp2 = await fetch(url2);
                if (!resp2.ok) throw new Error(`state fallback status ${resp2.status}`);
                const j2 = await resp2.json();
                setCounties(Array.isArray(j2) ? j2 : (j2.value || j2));
                return;
              } else {
                // We found a county row but it doesn't include State; show that single county as fallback
                setCounties([found]);
                return;
              }
            } else {
              setError('No matching county found in dataset');
              return;
            }
          } catch (e2) {
            setError(String(e2));
            return;
          }
        }
        setError(String(err));
      })
      .finally(() => setLoading(false));
  }, [name, data]);

  // selected county name normalized for highlighting
  const normalize = (s) => {
    if (!s) return '';
    return String(s).normalize('NFD').replace(/\p{Diacritic}/gu, '').replace(/[^a-z0-9\s]/gi, ' ').trim().toLowerCase().replace(/\s+/g, ' ');
  };
  const selectedCountyNorm = normalize(name);

  return (
    <div style={style}>
      <div style={{ marginBottom: 6 }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div style={{ fontSize: 14, lineHeight: '18px' }}>
            <div style={{ fontWeight: 700 }}>{data && data.State ? `État : ${data.State}` : name}</div>
            <div style={{ fontSize: 12, color: '#666' }}>{data && data.County ? `Comté sélectionné : ${data.County}` : `Sélection : ${name}`}</div>
          </div>
          <button onClick={onClose} style={{ border: 'none', background: 'transparent', cursor: 'pointer', fontSize: 16 }}>✕</button>
        </div>
      </div>

      {/* Top-level state summary if provided */}
      {data && (
        <div style={{ marginBottom: 8, fontSize: 13 }}>
          <div><strong>Population (état) :</strong> {fmt(data.population_sex)}</div>
          {data.Income != null && <div><strong>Income (moy) :</strong> {fmt(data.Income)}</div>}
          {data.HousingCost != null && <div><strong>Housing cost (moy) :</strong> {fmt(data.HousingCost)}</div>}
          {data.RiskScore != null && <div><strong>Risk score (moy) :</strong> {Number(data.RiskScore).toFixed(2)}</div>}
        </div>
      )}

      <div>
        <strong style={{ fontSize: 13 }}>Comtés / Détails</strong>
        {loading && <div style={{ marginTop: 6 }}>Chargement...</div>}
        {error && <div style={{ color: 'red', marginTop: 6 }}>Erreur: {error}</div>}
        {!loading && !error && counties && counties.length === 0 && <div style={{ marginTop: 6 }}>Aucun comté trouvé.</div>}
        {!loading && !error && counties && counties.length > 0 && (
          <table style={{ width: '100%', borderCollapse: 'collapse', marginTop: 8, fontSize: 13 }}>
            <thead>
              <tr>
                <th style={{ textAlign: 'left', padding: '6px 8px' }}>Comté</th>
                <th style={{ textAlign: 'right', padding: '6px 8px' }}>Population</th>
                <th style={{ textAlign: 'right', padding: '6px 8px' }}>Income</th>
                <th style={{ textAlign: 'right', padding: '6px 8px' }}>Housing</th>
                <th style={{ textAlign: 'right', padding: '6px 8px' }}>Risk</th>
              </tr>
            </thead>
            <tbody>
              {counties.map((c, i) => {
                const cNorm = normalize(c.County || c.County);
                const isSelected = selectedCountyNorm && cNorm && (cNorm === selectedCountyNorm || selectedCountyNorm.includes(cNorm) || cNorm.includes(selectedCountyNorm));
                return (
                  <tr key={i} style={{ borderTop: '1px solid #f1f1f1', background: isSelected ? '#fff8e1' : 'transparent' }}>
                    <td style={{ padding: '6px 8px' }}>{c.County}</td>
                    <td style={{ padding: '6px 8px', textAlign: 'right' }}>{fmt(c.population_sex)}</td>
                    <td style={{ padding: '6px 8px', textAlign: 'right' }}>{fmt(c.Income)}</td>
                    <td style={{ padding: '6px 8px', textAlign: 'right' }}>{fmt(c.HousingCost)}</td>
                    <td style={{ padding: '6px 8px', textAlign: 'right' }}>{Number(c.RiskScore).toFixed(2)}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
