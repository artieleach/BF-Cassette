/* Kinematic links for the assembled GLB. Geometry uses metres, with the shaft
   axes along Z. All motion is evaluated from the unloaded pose for scrubbing. */
import * as T from 'three';

function deform(geometry, offsets) {
  const p = geometry.attributes.position;
  p.setUsage(T.DynamicDrawUsage);
  geometry.boundingSphere ??= new T.Sphere();
  const rest = p.array.slice();
  return amount => {
    for (let i=0; i<rest.length; ++i) p.array[i] = rest[i]+amount*offsets[i];
    p.needsUpdate = true;
    geometry.computeBoundingBox();
    geometry.boundingBox.getBoundingSphere(geometry.boundingSphere);
  };
}

function wind(geometry, radius) {
  // Leave the 60 mm core fixed. Move the outer surface and interpolate the
  // decorative winding rings between those radii.
  const p = geometry.attributes.position;
  const offsets = new Float32Array(p.array.length);
  for (let i=0; i<p.count; ++i) {
    const x = p.getX(i), y = p.getY(i);
    const r = Math.hypot(x,y);
    const f = T.MathUtils.clamp((r*1000-30)/(radius-30),0,1);
    offsets[3*i] = x/r*f;
    offsets[3*i+1] = y/r*f;
  }
  const apply = deform(geometry, offsets);
  return r => apply(.001*(r-radius));
}

function spring(geometry, x, depth) {
  // The 12-turn extension spring has a moving hook and a fixed eye. Assign
  // each wire cross section its helix phase to keep the wire gauge constant.
  const p = geometry.attributes.position;
  const offsets = new Float32Array(p.array.length);
  for (let i=0; i<p.count; ++i) {
    const y = p.getY(i)*1000;
    let weight = 0;
    if (y<86.5) weight = 1;
    else if (y<=111.5) {
      const phase = Math.atan2(-p.getZ(i)*1000-depth,p.getX(i)*1000-x)/(2*Math.PI);
      const turn = Math.round((y-87)/2-phase)+phase;
      weight = T.MathUtils.clamp(1-turn/12,0,1);
    }
    offsets[3*i+1] = weight;
  }
  const apply = deform(geometry, offsets);
  return h => apply(.001*(h-79));
}

function bearing(geometry, inner) {
  // Each 608 mesh contains two distinct races. The capstan turns the inner
  // race. On the dancers and the pinch idlers only the outer race turns.
  const attrs = [geometry.attributes.position, geometry.attributes.normal];
  const moving = [];
  for (let i=0; i<attrs[0].count; ++i) {
    const r = Math.hypot(attrs[0].getX(i),attrs[0].getY(i));
    if ((r<.008)===inner) moving.push(3*i);
  }
  const rest = attrs.map(a => a.setUsage(T.DynamicDrawUsage).array.slice());
  return angle => {
    const c = Math.cos(angle), s = Math.sin(angle);
    for (let j=0; j<attrs.length; ++j) {
      const out = attrs[j].array, base = rest[j];
      for (const k of moving) {
        out[k] = c*base[k]-s*base[k+1];
        out[k+1] = s*base[k]+c*base[k+1];
      }
      attrs[j].needsUpdate = true;
    }
  };
}

export function createRig(meshes) {
  const links = [];
  const pivots = new Map();
  // Keep the viewer's exploded offsets on the original meshes. Their
  // fore/aft offsets are parallel to these rotation axes.
  function attach(m, x, y, angle=null, height=null) {
    const id = [m.parent.uuid,x,y,Boolean(angle)].join('/');
    let pivot = pivots.get(id);
    if (!pivot) {
      pivot = new T.Group();
      pivot.position.set(.001*x,.001*y,0);
      m.parent.add(pivot);
      pivots.set(id,pivot);
      links.push(state => {
        if (angle) pivot.rotation.z = angle(state);
        if (height) pivot.position.y = .001*height(state);
      });
    }
    m.geometry.translate(-.001*x,-.001*y,0);
    pivot.add(m);
  }

  for (const m of meshes) {
    const part = m.userData.part;
    const g = m.geometry;
    if (!g.boundingBox) g.computeBoundingBox();
    const i = g.boundingBox.max.x < .245 ? 0 : 1;
    const reelX = i ? 357 : 133;
    const rollerX = i ? 407 : 83;
    const height = s => s.heights[i];
    const reel = s => s.reels[i];
    const roller = s => s.rollers[i];
    if (m.userData.layer==='reels' ||
        /^(Supply|Take-up) · (5 mm motor shaft|aluminium reel hub|radial set screw|M3 × 8 shanks|reel hub screws)/.test(part)) {
      attach(m,reelX,191,reel);
    } else if (/^(Winding edges|Wound paper) ·/.test(part)) {
      attach(m,reelX,191,reel);
      const resize = wind(g,i ? 31.6 : 33);
      links.push(s => resize(s.radii[i]));
    } else if (part.includes(' tension · ')) {
      if (part.endsWith('return spring')) {
        const extend = spring(g,rollerX,part.includes('front') ? 23 : 121);
        links.push(s => extend(height(s)));
      } else if (part.endsWith('608 races')) {
        attach(m,rollerX,79,null,height);
        const turn = bearing(g,false);
        links.push(s => turn(roller(s)));
      } else if (/ · (roller|shield)$/.test(part)) {
        attach(m,rollerX,79,roller,height);
      } else if (/ · (Ø8 × 120 axle|axle retainers|opaque flag)$/.test(part)) {
        attach(m,rollerX,79,null,height);
      }
    } else if (/^(Capstan|Pinch) · .*608 races$/.test(part)) {
      const lower = part.startsWith('Capstan');
      attach(m,164,lower ? 45 : 64);
      const turn = bearing(g,lower);
      links.push(s => turn(lower ? s.capstan : s.pinch));
    } else if (/^Pinch · .*shield$/.test(part)) {
      attach(m,164,64,s => s.pinch);
    } else if (/^Feed · (5 mm motor shaft|5 to 8 mm flex coupling|coupling set screws)/.test(part) ||
               /^Drive · (grooved capstan|.*#9 tire)/.test(part) ||
               /^Capstan · (Ø8 × 120 shaft|shaft retainers)/.test(part)) {
      attach(m,164,45,s => s.capstan);
    }
  }
  return state => { for (const apply of links) apply(state); };
}
