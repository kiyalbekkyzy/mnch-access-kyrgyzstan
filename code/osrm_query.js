// OSRM validation sample (run in a browser tab opened at https://router.project-osrm.org, 16 Dec 2026).
// S: [lon, lat] of 600 demand blocks drawn with probability proportional to births (seed 7);
// F: [lon, lat] of the 42 proxy facilities. Output per block: driving minutes to the nearest
// facility, its index, route km and the distance (m) from the block to the snapped road.
// The result is stored in data/processed/osrm_validation_sample.csv.
async function osrmNearest(S, F) {
  const out = [];
  for (let b = 0; b < S.length; b += 58) {
    const src = S.slice(b, b + 58);
    const coords = src.concat(F).map(c => c[0] + ',' + c[1]).join(';');
    const si = [...Array(src.length).keys()].join(';');
    const di = F.map((_, k) => src.length + k).join(';');
    const r = await fetch(`/table/v1/driving/${coords}?sources=${si}&destinations=${di}&annotations=duration,distance`);
    const j = await r.json();
    j.durations.forEach((row, i) => {
      let m = Infinity, k = -1;
      row.forEach((v, q) => { if (v !== null && v < m) { m = v; k = q; } });
      out.push([b + i, m / 60, k, j.distances[i][k] / 1000, j.sources[i].distance]);
    });
    await new Promise(res => setTimeout(res, 1200));   // be gentle with the public demo server
  }
  return out;
}
