// Run with node tools/assembly/check-program.mjs after regenerating the trace.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import print from './bb2.json' with {type:'json'};
import {program, atMove, duration, lastMove, turns} from './program.js';

const source=readFileSync(new URL('../../software/examples/bb2.bf',import.meta.url),'utf8').trim();
assert.equal(print.map(row=>row.symbol).join(''),'S'+source+'E');
assert.equal(lastMove,210);
assert.equal(atMove(0),0);
assert.equal(atMove(lastMove),duration);
assert.deepEqual(turns,[44,85,126,167].map(atMove));
assert.deepEqual(program(-1),program(0));
assert.deepEqual(program(duration+1),program(duration));

// Repeated visits to the same physical row must show the current cell.
const cells=new Map();
let prev=program(0), pointer=0, executed=0;
assert.equal(prev.mode,'start');
assert.equal(prev.row,0);
for(let i=0;i<=lastMove;i++){
  const t=atMove(i), s=program(t,false,true);
  assert.equal(s.move,i);
  assert.equal(s.guides,false);
  assert.ok(Math.abs(s.travel-8*(s.row-12))<1e-6);
  assert.equal(s.wound,s.travel);
  assert.ok(s.heights.every(h=>Math.abs(h-79)<.05));
  if(i){
    assert.ok(t>prev.time);
    assert.equal(s.row,prev.row+prev.direction);
    assert.equal(s.direction!==prev.direction,turns.includes(t));
  }
  const symbol=print[s.row].symbol;
  if(s.mode==='execute'){
    executed++;
    if(symbol==='>') pointer++;
    if(symbol==='<') pointer--;
    if(symbol==='+' || symbol==='-')
      cells.set(pointer,((cells.get(pointer)??0)+(symbol==='+'?1:255))%256);
  }
  if(i>=45 && i<=85 || i>=127 && i<=167) assert.equal(s.mode,'seek');
  assert.equal(s.executed,executed);
  assert.equal(s.cell,pointer);
  assert.equal(s.byte,cells.get(pointer)??0);
  prev=s;
}
assert.equal(prev.mode,'halt');
assert.equal(prev.row,46);
assert.equal(prev.executed,86);
assert.equal(prev.cell,0);
assert.equal(prev.byte,1);

// Continuous travel must visit every row in order, stay within the slots,
// conserve the paper between the two reels, and stop at the final mark.
prev=program(0);
const free=prev.lengths[0]+prev.lengths[1];
for(let frame=1;frame<=Math.ceil(duration*60);frame++){
  const s=program(frame/60);
  assert.ok(s.move===prev.move || s.move===prev.move+1);
  assert.ok(Math.abs(s.travel-8*(s.row-12))<=4+1e-8);
  assert.ok(s.heights.every(h=>h>64 && h<95));
  assert.ok(Math.abs(s.lengths[0]+s.lengths[1]-free)<.0001);
  assert.ok(prev.direction*(s.travel-prev.travel)>=-1e-8);
  assert.ok(prev.direction*(s.wound-prev.wound)>=-1e-8);
  prev=s;
}
assert.equal(prev.move,lastMove);
assert.equal(prev.wound,prev.travel);
assert.ok(prev.heights.every(h=>Math.abs(h-79)<.05));
console.log(`BB(2) passed ${lastMove} paper moves, ${turns.length} reversals and ${prev.executed} executed commands.`);
