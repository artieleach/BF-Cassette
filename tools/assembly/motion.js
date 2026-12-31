// Dimensions and directions follow transport.py. Units are mm, s and radians.
// The first bracket search in BB(2) actually travels from row 44 to row 3.
export const TURN = 9, PERIOD = 2*TURN;
const start = .08, run = 8.24, ramp = 1.16;
const pitch = 8, stroke = pitch*(44-3), speed = stroke/(run-ramp);
const thickness = .1, half = thickness/2;
const nominal = [33,31.6];

// All five runs of the BB(2) paper have the same acceleration and cruise
// speed. The first and last runs also cross the S and E framing marks.
export function makeRun(first,last){
  const direction=Math.sign(last-first), from=pitch*(first-12);
  const length=pitch*Math.abs(last-first), extra=(length-stroke)/speed;
  const span=run+extra, duration=Math.round(1000*(TURN+extra))/1000;
  function drive(t){
    // Half-cosine velocity ramps and a dwell at each end of the shuttle.
    const u = Math.min(span,Math.max(0,t-start));
    const v = Math.min(u,span-u);
    if(v>=ramp) return speed*(u-ramp/2);
    const distance = .5*speed*(v-ramp/Math.PI*Math.sin(v*Math.PI/ramp));
    return u<=span/2 ? distance : length-distance;
  }
  function atRow(row){
    // Invert the same motion curve for exact single stepping, even when
    // the drive is accelerating. Allow the reels to settle at both ends.
    if(row===first) return 0;
    if(row===last) return duration;
    const target=Math.abs(row-first)*pitch;
    let lo=0, hi=duration;
    for(let i=0;i<40;i++){
      const mid=(lo+hi)/2;
      if(drive(mid)<target) lo=mid; else hi=mid;
    }
    return (lo+hi)/2;
  }
  function pose(time,elapsed,guides,caughtUp=false){
    // Illustrative follower delay. The winding motors catch up during the
    // cruise. A brief delay at each ramp makes the spring response observable.
    const lag=.095+.245*Math.exp(-.62*(elapsed-1.47)**2)+.205*Math.exp(-.72*(elapsed-7.18-extra)**2);
    const travel=from+direction*drive(elapsed);
    const wound=caughtUp ? travel : from+direction*drive(elapsed-lag);
    return {time,elapsed,direction,travel,wound,guides,
      settled:elapsed>=start+span,turning:elapsed>start+span-ramp,
      ...mechanism(travel,wound)};
  }
  return {duration,atRow,pose};
}

const forward=makeRun(3,44), reverse=makeRun(44,3);
export function sample(time,guides=true){
  const t=(time%PERIOD+PERIOD)%PERIOD;
  return (t<TURN ? forward : reverse).pose(t,t%TURN,guides);
}

// Form common tangents between cylinders, then signed contact arcs. When
// constructing only lengths, skip vertices so the loop solver stays cheap.
function web(radii, heights, vertices){
  const rolls = [
    [133,191,radii[0]+half],[38,59.35,6.35+half],[83,heights[0],-14-half],
    [128,59.35,6.35+half],[362,59.35,6.35+half],[407,heights[1],-14-half],
    [452,59.35,6.35+half],[357,191,radii[1]+half]
  ];
  let s=0, previous, origin;
  const top=[], path=[];
  function sample([x,z,r],angle){
    const nx=-Math.sin(angle), nz=Math.cos(angle);
    path.push({s,x:x-r*nx,z:z-r*nz,nx,nz});
  }
  for(let i=0;i<rolls.length-1;i++){
    const [x,z,r]=rolls[i], [u,v,q]=rolls[i+1];
    const d=Math.hypot(u-x,v-z), a=Math.atan2(v-z,u-x)-Math.asin((q-r)/d);
    if(i){
      const turn=Math.atan2(Math.sin(a-previous),Math.cos(a-previous));
      const arc=turn*r;
      if(i===2 || i===5) top.push(s+arc/2);
      if(vertices){
        const from=s;
        for(let j=1;j<=32;j++){
          s=from+arc*j/32;
          sample(rolls[i],previous+turn*j/32);
        }
      } else s+=arc;
    } else if(vertices) sample(rolls[0],a);
    if(i===3) origin=s+245-x;
    s+=Math.sqrt(d*d-(q-r)**2);
    if(vertices) sample(rolls[i+1],a);
    previous=a;
  }
  for(const p of path) p.s-=origin;
  return {path, lengths:[origin,s-origin],top:top.map(t=>t-origin)};
}
const reference=web(nominal,[79,79],false);

function mechanism(travel,wound){
  const radii=nominal.map((r,i)=>Math.sqrt(r*r+(i?1:-1)*thickness*wound/Math.PI));
  // As the feed gains on the reels the left loop gets shorter and the
  // right gets longer. Invert each monotone length versus height relation.
  const requested=[reference.lengths[0]+wound-travel,reference.lengths[1]+travel-wound];
  const low=[60,60], high=[97,97], heights=[79,79];
  for(let step=0;step<22;step++){
    for(let i=0;i<2;i++) heights[i]=(low[i]+high[i])/2;
    const lengths=web(radii,heights,false).lengths;
    for(let i=0;i<2;i++) (lengths[i]<requested[i]?low:high)[i]=heights[i];
  }
  const {path,top,lengths}=web(radii,heights,true);
  // Integrate dL/r over the growing annulus. Both reels have the same
  // sense of rotation when viewed from the front, but different speeds.
  const reels=radii.map((r,i)=>2*wound/(nominal[i]+r));
  const rollers=top.map((s,i)=>-(travel-(s-reference.top[i]))/(14+half));
  const row=12+Math.round(travel/pitch);
  return {radii,heights,reels,rollers,row,capstan:-travel/(7.9+half),pinch:travel/(11+half),path,lengths};
}
