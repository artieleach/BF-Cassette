// Run with node tools/assembly/check-motion.mjs. All lengths are in mm.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {sample, TURN, PERIOD} from './motion.js';

const stock = .1, guide = 6.35 + stock/2, roller = 14 + stock/2;
const rows = readFileSync(new URL('../../software/examples/bb2.bf', import.meta.url), 'utf8').trim();
const first = sample(0);
const freeLength = s => s.path.at(-1).s - s.path[0].s;
const near = (got, want, label, tolerance = .0001) =>
  assert.ok(Math.abs(got-want) <= tolerance, `${label}: ${got} vs ${want}`);

// The first backward search must close on the matching opening bracket.
assert.equal(rows[43], ']');
let depth = 1, opening = 44;
while (depth && opening > 1) {
  opening -= 1;
  const ch = rows[opening-1];
  depth += (ch === ']') - (ch === '[');
}
assert.equal(opening, 3);
assert.equal(depth, 0);
for (const [t,row,direction] of [[0,3,1],[TURN,44,-1],[PERIOD,3,1]]) {
  const s = sample(t);
  assert.equal(s.row, row);
  assert.equal(s.direction, direction);
  near(s.travel, 8*(row-12), 'registered command');
  near(s.wound, s.travel, 'reels caught up');
  s.heights.forEach(h => near(h, 79, 'spring returned to rest', .05));
}
assert.deepEqual(sample(PERIOD), first);
for (const t of [0, TURN/2, TURN, TURN*1.5]) {
  assert.deepEqual(sample(t), sample(t-PERIOD));
  assert.deepEqual(sample(t,false), {...sample(t), guides:false});
}

// Assign each knot to its physical contact cylinder, independently of how
// finely the path is sampled. The sign indicates the side touching the strip.
function checkPath({path, radii, heights}) {
  const cylinders = [
    [133,191,radii[0]+stock/2], [38,59.35,guide], [83,heights[0],-roller],
    [128,59.35,guide], [362,59.35,guide], [407,heights[1],-roller],
    [452,59.35,guide], [357,191,radii[1]+stock/2]
  ];
  let prev, index = 0, chordSum = 0;
  const crests = [];
  for (const p of path) {
    near(Math.hypot(p.nx,p.nz), 1, 'unit print normal');
    const touches = ([x,z,r]) => Math.hypot(p.x+r*p.nx-x,p.z+r*p.nz-z) < 1e-6;
    const straight = !touches(cylinders[index]);
    if (straight) {
      index += 1;
      assert.ok(prev && index < cylinders.length && touches(cylinders[index]), 'misplaced contact');
    }
    if (prev) {
      const dx = p.x-prev.x, dz = p.z-prev.z, ds = p.s-prev.s;
      const chord = Math.hypot(dx,dz);
      assert.ok(ds > 0, 'increasing station');
      chordSum += chord;
      if (straight) {
        for (const n of [prev,p]) {
          near(dx, ds*n.nz, 'tangent X');
          near(dz, -ds*n.nx, 'tangent Z');
        }
        if (index === 4) {
          near(prev.z, 52.95, 'midplane at feed');
          near(p.z, 52.95, 'midplane at reader');
          near(prev.x-prev.s, 245, 'reader datum');
        }
      } else {
        const r = cylinders[index][2];
        const theta = Math.atan2(prev.nx*p.nz-prev.nz*p.nx, prev.nx*p.nx+prev.nz*p.nz);
        near(ds, r*theta, 'signed arc length');
        near(chord, 2*r*Math.sin(theta/2), 'facet chord');
        if (r < 0 && prev.nx < 0 && p.nx >= 0)
          crests.push(prev.s-roller*Math.asin(prev.nx));
      }
    }
    prev = p;
  }
  assert.equal(index, cylinders.length-1);
  assert.equal(crests.length, 2);
  const deficit = path.at(-1).s-path[0].s-chordSum;
  assert.ok(deficit >= -1e-8 && deficit < .05, 'ribbon discretisation exceeds half the paper thickness');
  return crests;
}

let low = Infinity, high = -Infinity, worst = 0;
const crests0 = checkPath(first);
const frames = Math.ceil(PERIOD*60);
let prev = first;
for (let frame = 0; frame <= frames; frame++) {
  const s = sample(frame*PERIOD/frames);
  assert.equal(s.direction, s.time < TURN ? 1 : -1);
  assert.ok(Math.abs(s.travel - (s.row-12)*8) <= 4 + 1e-8, 'nearest printed row');
  const crests = checkPath(s);
  const advance = s.travel-first.travel;
  const transferred = s.wound-first.wound;
  const drift = freeLength(s)-freeLength(first);
  near(drift, 0, 'total free paper');
  worst = Math.max(worst,Math.abs(drift));
  near(s.pinch*(11+stock/2), s.travel, 'pinch spin');
  near(-s.capstan*(7.9+stock/2), s.travel, 'capstan spin');
  assert.ok(prev.direction*(s.travel-prev.travel) >= -1e-8, 'unexpected feed reversal');
  assert.ok(prev.direction*(s.wound-prev.wound) >= -1e-8, 'unexpected winding reversal');
  for (const side of [0,1]) {
    const h = s.heights[side], radius = s.radii[side], r0 = first.radii[side];
    low = Math.min(low,h); high = Math.max(high,h);
    assert.ok(h > 64 && h < 95, 'spring roller reached a limit sensor');
    const orientation = side ? 1 : -1;
    const woundChange = Math.PI*(radius**2-r0**2)/stock;
    near(woundChange, orientation*transferred, 'winding area');
    const endpoint = side ? -1 : 0;
    const loopChange = orientation*(s.path.at(endpoint).s-first.path.at(endpoint).s);
    near(loopChange + woundChange, orientation*advance, 'loop plus winding');
    if (Math.abs(loopChange) > 1)
      assert.ok(loopChange*(h-first.heights[side]) > 0, 'slack must lift the roller');
    near((s.reels[side]-first.reels[side])*(radius+r0)/2, transferred, 'reel spin');
    // The moving crest changes which paper station crosses the roller.
    near(-(s.rollers[side]-first.rollers[side])*roller,
      advance-(crests[side]-crests0[side]), 'roller spin');
  }
  prev = s;
}
assert.ok(low < 78 && high > 80, 'expected a visible tension response');
console.log(`Passed ${frames+1} poses, rows 3 → 44 → 3. Roller heights ${low.toFixed(2)}–${high.toFixed(2)} mm. Maximum free length drift ${worst.toFixed(6)} mm.`);
