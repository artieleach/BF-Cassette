// Replay every visit to a printed row, including scans for matching brackets.
// Keep the move index separate from the row. Row 43 alone is visited five
// times with different data cells, execution counts and directions.
import trace from './trace.json' with {type:'json'};
import {makeRun} from './motion.js';

export const lastMove=trace.length-1;
const runs=[], times=[0];
let start=0;
for(let i=0;i<lastMove;){
  const first=trace[i].row, dir=trace[i+1].row-first;
  let end=i+1;
  while(end<lastMove && trace[end+1].row-trace[end].row===dir) end++;
  const run=makeRun(first,trace[end].row);
  runs.push({start,offset:i,first,pose:run.pose});
  for(let j=i+1;j<end;j++) times.push(start+run.atRow(trace[j].row));
  // Match the millisecond ticks on the scrubber at reversals and halt.
  start=Math.round(1000*(start+run.duration))/1000;
  times.push(start);
  i=end;
}
export const duration=times[lastMove];
export const turns=runs.slice(1).map(run=>run.start);

export function atMove(i){
  return times[Math.max(0,Math.min(lastMove,Math.round(i)))];
}

export function program(time,guides=true,caughtUp=false){
  const t=Math.max(0,Math.min(duration,time));
  const run=runs.findLast(run=>t>=run.start);
  const sample=run.pose(t,t-run.start,guides,caughtUp);
  const move=run.offset+Math.abs(sample.row-run.first);
  return {...sample,move,...trace[move]};
}
