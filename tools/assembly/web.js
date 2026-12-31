// A material coordinate s stays fixed to the strip. At the reader s=0 in the
// geometric path, and a positive travel carries each printed mark to the right.
import * as T from 'three';

const back = -.05, face = .035, ink = .05; // mm, same layers as transport.py
const white = new T.Color(0xffffff), orange = new T.Color(0xd4470d);

// Reuse the GLB mesh nodes and their materials for identification, selection
// and hiding. Split every printed feature at the same bends as the web itself.
function surface(mesh, capacity, colored = false){
  const g = new T.BufferGeometry();
  const index = new Uint16Array(capacity*6);
  for(let i=0; i<capacity; i++){
    const a=4*i;
    index.set([a,a+1,a+2, a+2,a+1,a+3],i*6);
  }
  g.setIndex(new T.BufferAttribute(index,1));
  const attribute = name => {
    const attr = new T.BufferAttribute(new Float32Array(capacity*12),3);
    g.setAttribute(name,attr.setUsage(T.DynamicDrawUsage));
    return attr;
  };
  const position=attribute('position'), normal=attribute('normal');
  const color=colored ? attribute('color') : null;
  if(colored){
    mesh.material=mesh.material.clone();
    mesh.material.vertexColors=true;
  }
  // Keep usable bounds during setup, until the first update fills the arrays.
  g.boundingBox=mesh.geometry.boundingBox?.clone() ?? new T.Box3();
  mesh.geometry.dispose();
  mesh.geometry=g;
  g.boundingSphere=new T.Sphere();

  let n=0;
  function vertex(p,y,h,side,paint){
    position.setXYZ(n,(p.x+h*p.nx)*.001,(p.z+h*p.nz)*.001,-y*.001);
    // side=0 is an edge normal. The face normal points towards the ink.
    normal.setXYZ(n,side*p.nx,side*p.nz,side ? 0 : (y===43 ? 1 : -1));
    if(color) color.setXYZ(n,paint.r,paint.g,paint.b);
    n++;
  }
  function panel(a,b,y0,y1,h,paint=white){
    const side=y1>y0 ? 1 : -1;
    vertex(a,y0,h,side,paint); vertex(b,y0,h,side,paint);
    vertex(a,y1,h,side,paint); vertex(b,y1,h,side,paint);
  }
  function edge(a,b,y,paint=white){
    const h0=y===43 ? back : face, h1=y===43 ? face : back;
    vertex(a,y,h0,0,paint); vertex(b,y,h0,0,paint);
    vertex(a,y,h1,0,paint); vertex(b,y,h1,0,paint);
  }
  function finish(){
    if(n>capacity*4) throw new Error('Paper mesh capacity exceeded');
    g.setDrawRange(0,n/4*6);
    for(const attr of Object.values(g.attributes)){
      attr.count=n;
      attr.clearUpdateRanges();
      attr.addUpdateRange(0,n*3);
      attr.needsUpdate=true;
    }
    g.computeBoundingBox();
    g.boundingBox.getBoundingSphere(g.boundingSphere);
    n=0;
  }
  return {panel,edge,finish};
}

// Interpolate on the tessellated chord, including its offset normal, so the
// print lies on the same cylinder facets as its supporting stock.
function point(a,b,s){
  // Snap submicron slivers to the knot. They otherwise approach the precision
  // of the GPU's float positions when a print edge crosses a roller vertex.
  if(s-a.s<.0003) return a;
  if(b.s-s<.0003) return b;
  const t=(s-a.s)/(b.s-a.s);
  return {s,x:a.x+t*(b.x-a.x),z:a.z+t*(b.z-a.z),
          nx:a.nx+t*(b.nx-a.nx),nz:a.nz+t*(b.nz-a.nz)};
}

function spans(path,start,end,emit){
  let lo=0,hi=path.length-1;
  if(end<=path[lo].s || start>=path[hi].s) return;
  while(hi-lo>1){
    const m=(lo+hi)>>1;
    if(path[m].s<=start) lo=m;
    else hi=m;
  }
  let a=start<=path[lo].s ? path[lo] : point(path[lo],path[hi],start);
  for(let j=hi;j<path.length;j++){
    const b=path[j];
    if(end<=b.s){
      const stop=point(path[j-1],b,end);
      if(a!==stop) emit(a,stop);
      return;
    }
    if(a!==b) emit(a,b);
    a=b;
  }
}

export function createWeb(meshes,print){
  const part = prefix => meshes.find(m=>m.userData.part.startsWith(prefix));
  const web=surface(part('58 mm paper'), 2048, true);
  const dots=surface(part('BB(2) · nine'), 2560);
  const symbols=surface(part('BB(2) · command'), 2560);
  const patches=[];
  print.forEach(({bits,glyph},row)=>{
    const center=(12-row)*8;
    for(let lane=0;lane<9;lane++){
      if(bits[lane]==='1') patches.push([dots,center-1.45,2.9,61+4*lane-1.45,2.9]);
    }
    // Merge adjacent pixels within each row of the 5 × 7 glyph.
    glyph.forEach((bits,j)=>{
      let start=-1;
      for(let i=0;i<=5;i++){
        if(bits & (16>>i)){
          if(start===-1) start=i;
        }else if(start!==-1){
          // The mirror maps paper depth to decreasing display height.
          patches.push([symbols,center+(start-2.5)*.74,(i-start)*.74,53+(j-3.5)*.74,.74]);
          start=-1;
        }
      }
    });
  });

  return ({path,travel,guides})=>{
    const stripe=guides ? orange : white;
    for(let i=1;i<path.length;i++){
      const a=path[i-1],b=path[i];
      const y=guides ? 47.9 : 43;
      web.panel(a,b,y,101,face);
      web.panel(a,b,101,y,back);
      web.edge(a,b,43,stripe);
      web.edge(a,b,101);
      if(guides){
        web.panel(a,b,43,44.2,face,stripe);
        web.panel(a,b,44.2,43,back,stripe);
      }
    }
    // An optional witness stripe follows both faces of the front margin.
    // Divide the strip by arc length so dash spacing survives a reversal.
    if(guides){
      const first=Math.floor((path[0].s-travel)/12);
      for(let i=first;travel+i*12<path[path.length-1].s;i++){
        const paint=i%2 ? white : orange;
        spans(path,travel+i*12,travel+(i+1)*12,(a,b)=>{
          web.panel(a,b,44.2,47.9,face,paint);
          web.panel(a,b,47.9,44.2,back,paint);
        });
      }
    }
    for(const [layer,x,w,y,h] of patches){
      spans(path,travel+x,travel+x+w,(a,b)=>layer.panel(a,b,y,y+h,ink));
    }
    web.finish(); dots.finish(); symbols.finish();
  };
}
