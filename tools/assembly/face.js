// Reuse the switches, legends and dial in the GLB. Rotation and key travel
// are local to the face even if its group moves in the exploded view.
import * as T from 'three';

const actions = ['RUN','PAUSE','STEP','RESET','Speed'];
const labels = {
  RUN:'Run · start or resume BB(2)',
  PAUSE:'Pause the paper',
  STEP:'Step · one paper row',
  RESET:'Reset · return to S',
  Speed:'Speed · drag, scroll or tap'
};
const coords = [75,97,119,141,371];
const point = new T.Vector3();
const caps = / · (momentary button|key symbol)$/;
const dial = /^Speed · (hub|transparent grip|pointer)$/;
const speedAngles = [220,142,63,-40].map(a=>T.MathUtils.degToRad(a)-Math.atan2(8.5,4.6));

export function createFace({meshes,canvas,camera,pick,update,activate,enabled,clear}) {
  const speed=document.querySelector('#speed');
  const pressed=new Map(), moving=[], switches=[];
  const group=new T.Group();
  group.position.set(.371,.037,0);
  for(const m of meshes){
    const name=m.userData.part;
    const key=actions.find(k=>name.startsWith(k+' · '));
    if(!key) continue;
    if(!/ · (spades|switch barrel|collar)$/.test(name)) m.faceKey=key;
    if(dial.test(name)){
      if(!group.parent) m.parent.add(group);
      m.geometry.translate(-.371,-.037,0);
      group.add(m);
    }
    if(caps.test(name)){
      const top=name.endsWith('key symbol');
      const pivot=new T.Group();
      pivot.position.z=.0029;
      m.geometry.translate(0,0,-.0029);
      m.parent.add(pivot);
      pivot.add(m);
      const base=m.material;
      const highlighted=base.clone();
      highlighted.emissive.set(top?0xffe8a3:0xb84a0a);
      moving.push({key,pivot,m,base,highlighted});
      if(!top) switches[actions.indexOf(key)]=m;
    }
  }
  switches[4]=meshes.find(m=>m.userData.part==='Speed · transparent grip');
  let hovering=null, hold=null;
  const active = () => enabled() && camera.getWorldDirection(point).z<-.16;
  function hit(e,m){
    if(e.shiftKey || !active()) return null;
    if(m?.faceKey) return m.faceKey;
    // A tap on the wood next to a small key still counts. Assign the
    // nearest centre so neighbouring keys never have ambiguous hit areas.
    if(m && !/^Removable (face|front) · /.test(m.userData.part)) return null;
    const rect=canvas.getBoundingClientRect();
    let radius=e.pointerType==='touch'?21:12, best=null;
    for(let i=0;i<switches.length;i++){
      if(!switches[i]?.visible) continue;
      point.set(.001*coords[i],.037,i===4?.016:.006).project(camera);
      const d=Math.hypot(e.clientX-rect.left-(1+point.x)*rect.width/2,
                         e.clientY-rect.top-(1-point.y)*rect.height/2);
      if(d<radius){radius=d;best=actions[i];}
    }
    return best;
  }
  function hover(e,m){
    const key=e ? hit(e,m) : null;
    if(key!==hovering){
      hovering=key;
      canvas.style.cursor=key==='Speed'?'ew-resize':key?'pointer':'';
      update();
    }
    return labels[key];
  }
  function flash(key){
    pressed.set(key,performance.now()+185);
    update();
  }
  function pose(){
    group.rotation.z=speedAngles[speed.selectedIndex];
    const now=performance.now();
    for(const [k,t] of pressed) if(t<=now) pressed.delete(k);
    for(const {key,pivot,m,base,highlighted} of moving){
      const down=pressed.has(key)||hold?.key===key;
      pivot.scale.z=down?.52:1;
      if(m.material===base || m.material===highlighted){
        highlighted.emissiveIntensity=down?.95:.25;
        m.material=down || key===hovering ? highlighted : base;
      }
    }
    return !!pressed.size;
  }
  function dialTo(i){
    speed.selectedIndex=T.MathUtils.clamp(i,0,speed.options.length-1);
    speed.dispatchEvent(new Event('change'));
    update();
  }
  function pointerDown(e){
    if(e.button!==0 || !e.isPrimary || e.shiftKey || !active()) return;
    const key=hit(e,pick(e));
    if(!key) return;
    e.stopImmediatePropagation();
    e.preventDefault();
    clear();
    canvas.focus({preventScroll:true});
    canvas.setPointerCapture(e.pointerId);
    hold={key,id:e.pointerId, x:e.clientX,y:e.clientY,index:speed.selectedIndex,moved:false};
    update();
  }
  function pointerMove(e){
    if(!hold || hold.id!==e.pointerId) return;
    e.stopImmediatePropagation();
    const dx=e.clientX-hold.x,dy=hold.y-e.clientY;
    if(Math.hypot(dx,dy)>7) hold.moved=true;
    if(hold.key==='Speed' && hold.moved) {
      const delta=Math.abs(dx)>Math.abs(dy)?dx:dy;
      dialTo(hold.index+Math.round(delta/28));
    }
  }
  function release(e){
    if(!hold || hold.id!==e.pointerId) return;
    e.stopImmediatePropagation();
    const {key,moved,x,y,index}=hold;
    hold=null;
    if(canvas.hasPointerCapture(e.pointerId)) canvas.releasePointerCapture(e.pointerId);
    if(e.type==='pointerup' && !moved && Math.hypot(e.clientX-x,e.clientY-y)<8){
      if(key==='Speed') dialTo((index+1)%speed.options.length);
      else {flash(key);activate(key);}
    }
    update();
  }
  // Catch only real control gestures before OrbitControls captures them.
  canvas.tabIndex=0;
  canvas.addEventListener('pointerdown',pointerDown,true);
  canvas.addEventListener('pointermove',pointerMove,true);
  for(const type of ['pointerup','pointercancel','lostpointercapture']) canvas.addEventListener(type,release,true);
  canvas.addEventListener('wheel',e=>{
    if(!active() || e.ctrlKey || e.shiftKey || hit(e,pick(e))!=='Speed') return;
    e.preventDefault();
    e.stopImmediatePropagation();
    dialTo(speed.selectedIndex-Math.sign(e.deltaY));
  },{capture:true,passive:false});
  speed.addEventListener('change',update);
  return {pose,hover,flash};
}
