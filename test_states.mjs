// Checks the state outlines the guess map draws at low zoom. Run with
// `node test_states.mjs` (or `task test`).
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const states = JSON.parse(readFileSync('web/us-states.json', 'utf8'));

// The lower 48 and DC: the playable area, and nothing the map never shows.
assert.equal(Object.keys(states).length, 49);
assert.ok(!('Alaska' in states) && !('Hawaii' in states));

// The page reads each point as [lng, lat] and flips it for Leaflet. A file in
// the other order would draw nothing visible rather than fail, so pin it here:
// every point sits inside the lower 48's box with a little slack for coasts.
for (const [name, rings] of Object.entries(states)) {
  assert.ok(rings.length > 0, name);
  for (const ring of rings) {
    assert.ok(ring.length >= 4, `${name}: a ring needs an area`);
    for (const [lng, lat] of ring) {
      assert.ok(lng > -126 && lng < -65 && lat > 23 && lat < 50, `${name}: ${lng}, ${lat}`);
    }
  }
}
