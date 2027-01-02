import * as T from 'three';
import {sample,TURN,PERIOD} from './motion.js';
import {createRig} from './rig.js';
import {createWeb} from './web.js';
import {makeOverlay,pairFrame} from './overlay.js';
import print from './bb2.json';
import {program,atMove,turns,lastMove,duration} from './program.js';
import {createFace} from './face.js';
import {setupCatalog} from './catalog.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {Reflector} from 'three/addons/objects/Reflector.js';

const $ = s => document.querySelector(s);
const vec = (x,y,z) => new T.Vector3(x,z,-y).multiplyScalar(.001);
const area = $('#viewport'), tray = $('#tray'), tip = $('#tip'), info = $('#selection');
const groups = {
  front:'Face, windows & controls', mask:'Window masking', lid:'Top panel', sides:'Sides & cleats',
  back:'Rear panels', base:'Deck', covers:'Front reel halves', reels:'Rear reel halves',
  paper:'Paper & printed code', transport:'Guides & rollers', motors:'Motors & mounts',
  optics:'Camera, mirror & bed', display:'Byte display', electronics:'Pi, drivers & cables',
  power:'Power inlet & PowerBlock', adapter:'External 12 V adapter'
};
const open = ['front','mask','lid','sides'];
const film=location.hash==='#film';
if(film) document.body.classList.add('film');
const views = {
  'Motion': [[...open,'covers'],[-.058,-1,.475],'Tape reversal',
    'The motor roles swap at rows 44 and 3. A spring lifts its roller to absorb slack. Greater tension pulls it down. The motor lag is illustrative.',[245,91,136],.574],
  'Face': [[],[0,-1,0],'Front controls',
    'Press the keys on the cassette. Step advances one row, including during a bracket search. Drag or tap the speed knob. Reset returns to the start mark.',[245,0,150],.522],
  'Inside': [open, [-.32,-1,.32], 'Inside the cassette',
    'The paper runs under the fixed guides and over both spring rollers. The pinch drive on the left of the reader advances it 8 mm per command.'],
  'Exterior': [[], [.44,-1,.235], 'Satin walnut enclosure',
    'The 5.16 mm walnut plywood has matching iron-on edges. Press the keys to run the tape, drag the speed dial or shift-click to inspect a control.'],
  'Edging': [[], [.78,-1,.68], 'Walnut edge banding',
    'The front has two end strips and a continuous top strip. The lid has two end strips. Measure the thickness of a bonded sample before using the 0.50 mm allowance.', [448,25,269],.172],
  'Paper path': [[...open,'covers'], [-.26,-1,.79], 'Threading the web',
    'The front reel halves are hidden. Follow the 58 mm strip from the left roll, through the feed and reader, to the right roll. The motors exchange roles on reverse moves.'],
  'Reader': [[...open,'display'], [0,-1,.002], 'Reader and mirror',
    'The camera looks down at nine code lanes. The 45° mirror reflects the symbol between the two red lines. Watch the matching bracket pass the red cursor as the tape reverses.', [245,53,86],.225],
  'Rear drive': [[...open,'back'], [.57,1,.5], 'The three drives',
    'The upper motors turn the reels through aluminium hubs. The lower motor uses a 5 to 8 mm coupling and a 1.75 mm shim. Its bracket fits under the rear step.'],
  'Power': [[...open,'back'], [-.30,1,1.06], 'One 12 V cable',
    'Turning the rear DPST switch OFF cuts motor and lamp power immediately. The second pole asks the PowerBlock service to shut down the Pi. Wait for the yellow STATUS LED to go dark before unplugging or restarting.', [285,174,120],.397],
  'Controller': [[...open,'back','base','covers','reels','paper','transport','motors','optics','display'],
    [-.20,-1,.15], 'PowerBlock on the Pi',
    'The switch’s second pole and the yellow STATUS LED connect separately to PowerBlock. It uses BCM 17 and 18, so the feed motor’s STEP signal moves to BCM 24.', [233,147,230],.182],
  'Exploded': [['mask'], [.82,-1,.57], 'Assembly order',
    'Drag the slider to bring the panels, reel halves and drive assemblies together. The offsets show where parts belong. Cable routes remain fixed to their groups.']
};
const shifts = {
  front:[0,-267,0],lid:[0,3,137],back:[0,178,0],base:[0,0,-76],
  covers:[0,-136,0],reels:[0,46,0],motors:[0,88,0],electronics:[0,117,0],power:[0,117,0],adapter:[0,117,0],
  display:[0,-90,0],optics:[0,0,0],mask:[0,59,0]
};
let preset='Inside', selected, original, meshes=[], renderer, controls, camera, scene, mirror, floor;
let framePending=false, layoutReady=false, distance=0;
const buttons={}, viewButtons={}, ray=new T.Raycaster();
const enabled = key => buttons[key].getAttribute('aria-pressed')==='true';
const set = (btn,b) => btn.setAttribute('aria-pressed',String(b));
const visible = m => enabled(m.layer) && !m.removed && !(preset==='Motion' && m.cutaway && !distance);
let animateWeb, animateRig, annotate, state, clock=0, running=false, lastTick=null, marker;
let showGuides=true, detail=0, faceZoom=0, face, full=false, registered=false;
const lamps=[];
const readout=$('#machine');
const faceViews=$('#faceViews');
const powerViews=$('#powerViews');
const supplyViews=[
  null,
  [[-.20,1,.28],[333,221,49],.168,'Rear power panel',
    'The yellow status light sits between the two-pole rocker and the 12 V jack. The rocker itself is unlit. The two purple leads run to the PowerBlock switch input.'],
  [[-.34,1,1.05],[183,256,46],.48,'Adafruit 352 · 12 V, 5 A',
    'The external adapter feeds the single rear jack. The casing, label and plug details are illustrative. Both cords are shortened to keep the connections in view.']
];
function powerCamera(index){
  choose(null);
  const [,dir,title,description,target,width]=views.Power;
  const [angle,center,span,heading,text]=supplyViews[index] || [dir,target,width,title,description];
  for(const key in buttons)
    set(buttons[key],key==='adapter'?index===2:index!==0 || !views.Power[0].includes(key));
  for(const m of meshes) m.removed=false;
  move(0);
  viewTo(vec(...center),vec(...angle).normalize(),span/(2*Math.tan(camera.fov*Math.PI/360)*Math.min(1.5,camera.aspect)));
  powerViews.querySelectorAll('button').forEach((b,i)=>set(b,index===i));
  $('#caption b').textContent=heading;
  $('#caption p').textContent=text;
}
const help=$('#help');
const hint=matchMedia('(pointer:coarse)').matches ? 'Drag to rotate · Pinch to zoom · Tap a part' : help.textContent;
const hud=$('#tracking');
const slide=$('#timeline');
const activeView=()=>preset==='Motion' || preset==='Paper path';
function pose(){
  updateReadout();
  animateRig(state);
  animateWeb(state);
}
function updateReadout(){
  const guides=showGuides && !distance;
  state=full ? program(clock,guides,registered) : sample(clock,guides);
  const row=print[state.row];
  marker.userData.part='BB(2) · command '+state.row+' at reader';
  const byte=full ? state.byte : row[state.direction===1?'forward':'reverse'];
  for(const lamp of lamps){
    if(selected!==lamp) lamp.material=lamp.lights[byte & lamp.bit ? 1 : 0];
  }
  if(full){
    const status=clock>=duration?'Halted':running?'Running':clock===0?'Ready':'Paused';
    const mode=state.mode==='seek'?'Search':state.mode==='execute'?'Execute':state.mode==='start'?'Start':'End';
    if($('#runState').textContent!==status) $('#runState').textContent=status;
    $('#runState').classList.toggle('playing',running);
    $('#counts').textContent=state.move+' / '+lastMove+' moves';
    $('#dataCell').textContent='Cell '+state.cell+' · Byte '+state.byte;
    $('#ops').textContent=mode+' · '+state.executed+' executed';
    $('#binary').textContent=state.byte.toString(2).padStart(8,'0');
    $('#stepKey').disabled=clock>=duration;
  }
  if(detail && preset==='Motion' && !distance){
    const i=detail-1, h=state.heights[i], unwinding=i===(state.direction===1?0:1);
    $('#caption b').textContent=(i?'Right':'Left')+' roller · '+h.toFixed(1)+' mm';
    const explanation=state.settled ?
      'The feed has stopped. As the reels catch up, the roller returns to its nominal 79 mm height.' :
      unwinding ? 'This reel supplies paper. When the feed pulls faster than the reel pays out, the roller drops and the spring stretches.' :
      'This reel winds paper. When the feed delivers more than the reel collects, the spring lifts the roller to take up the slack.';
    // Announce changes of role only, without reading out every new height.
    const caption=$('#caption p');
    if(caption.textContent!==explanation) caption.textContent=explanation;
  }
  const label=full && state.mode==='halt'?'End':state.settled?'Swapping':state.direction===1?'Forward →':'← Reverse';
  $('#phase b').textContent=label;
  $('#phase b').style.color=state.direction===1?'#ac401b':'#006c64';
  $('#phase small').textContent='Row '+String(state.row).padStart(2,'0')+'   '+row.symbol;
  $('#progress').textContent=clock.toFixed(1)+'s';
  slide.value=clock;
  slide.setAttribute('aria-valuetext',label+', row '+state.row+', '+clock.toFixed(1)+' seconds');
}
function paint(){
  // The live mirror costs a second draw of the scene. Only render it when
  // the reflective face can be seen and the camera looks into the slit.
  mirror.visible=mirror.source.visible && !film && (preset==='Reader' ||
    (camera.position.y<.25 && camera.position.z>-.053 && !(preset==='Face' && faceZoom)));
  renderer.shadowMap.needsUpdate=true;
  renderer.render(scene,camera);
  const eye=camera.position.clone().sub(controls.target).normalize();
  annotate(state,camera,{w:area.clientWidth,h:area.clientHeight,pixel:renderer.getPixelRatio(),
    film,show:activeView() && !distance, visible:eye.z>.62 && !enabled('front'),
    reels:!detail && (enabled('reels')||enabled('covers')),covers:enabled('covers'),rollers:enabled('transport'),feed:enabled('transport')});
}
function play(on){
  if(on && distance) setView('Motion');
  if(on && full && clock>=duration) clock=0;
  if(on) registered=false;
  running=on;
  lastTick=null;
  $('#play').textContent=on?'Ⅱ  Pause':'▶  Play';
  $('#play').setAttribute('aria-label',on?'Pause':'Play');
  update();
}
function sequence(useProgram,t=0){
  full=useProgram;
  readout.hidden=!full;
  $('#play').hidden=full;
  slide.max=full ? duration : PERIOD;
  slide.setAttribute('aria-label',full?'BB(2) program time':'Tape position in the 18 second sequence');
  clock=t;
  registered=false;
  play(false);
}
function operate(key){
  if(!full){
    // Enter the first BB(2) pass on the same row if an exterior key is
    // pressed during the reversal loop. A backward search has its own index.
    const step=state.direction>0 ? state.row : 88-state.row;
    sequence(true,atMove(step));
  }
  if(key==='RUN') play(true);
  if(key==='PAUSE') play(false);
  if(key==='RESET' || key==='STEP'){
    play(false);
    clock=key==='RESET' ? 0 : atMove(program(clock).move+1);
    registered=true;
  }
  updateReadout();
  update();
}
function frameFace(index=0){
  faceZoom=index;
  const back=index===3;
  const [x,z,width,height]=[[245,150,.531,.365],[108,47,.161,.112],
    [371,44,.127,.105],[132,40,.161,.095]][index];
  const span=Math.max(width/camera.aspect,height);
  const center=vec(x,back?10:index?-5:0,z);
  viewTo(center,vec(0,back?1:-1,0).normalize(),span/(2*Math.tan(camera.fov*Math.PI/360)));
  faceViews.querySelectorAll('button').forEach((b,i)=>set(b,index===i));
  $('#caption b').textContent=back?'Adafruit 5545':views.Face[2];
  $('#caption p').textContent=back ?
    'The PCF8574 board beside Reset reads the four switches and the speed encoder over I²C. This view shows the inside of the detached front panel. Signal leads are omitted.' : views.Face[3];
  help.textContent=back ? hint : 'Tap a key · Drag the dial · Shift-click to inspect';
}
function faceCamera(i){
  choose(null);
  if(i===3 || faceZoom===3){
    for(const key in buttons) set(buttons[key],key!=='adapter' && (i!==3 || key==='front'));
    for(const m of meshes) m.removed=false;
    move(0);
  }
  frameFace(i);
}

function frameTransport(which=0){
  detail=which;
  $('#caption b').textContent=views.Motion[2];
  $('#caption p').textContent=views.Motion[3];
  const target=which ? vec(which===1?101:389,71,73) : vec(...views.Motion[4]);
  const dir=vec(...(which ? [which===1?-.32:.32,-1,.56] : views.Motion[1])).normalize();
  const span=which ? Math.max(.235/camera.aspect,.163) :
    Math.max(views.Motion[5]/camera.aspect,film ? .543 : .49);
  viewTo(target,dir,span/(2*Math.tan(camera.fov*Math.PI/360)));
  document.querySelectorAll('#detail button').forEach((b,i)=>set(b,i===which));
}
function player(){
  animateRig=createRig(meshes);
  animateWeb=createWeb(meshes,print);
  annotate=makeOverlay(hud);
  marker=meshes.find(m=>m.userData.part.startsWith('BB(2) · command'));
  const lights=['LED 2','LED 1'].map(name=>meshes.find(m=>m.userData.part===name).material);
  face=createFace({meshes,canvas:renderer.domElement,camera,pick,update,activate:operate,
    enabled:()=>!distance && enabled('front'),clear:()=>{choose(null); if(compact.matches)panel(false);}});
  for(const b of readout.querySelectorAll('[data-key]')){
    b.onclick=()=>{face.flash(b.dataset.key);operate(b.dataset.key);};
  }
  $('#loop').onclick=()=>{sequence(false);setView('Motion');play(true);};
  faceViews.querySelectorAll('button').forEach((b,i)=>b.onclick=()=>faceCamera(i));
  powerViews.querySelectorAll('button').forEach((b,i)=>b.onclick=()=>powerCamera(i));
  for(const m of meshes){
    if(/^LED [0-9]+$/.test(m.userData.part)){
      m.bit=Number(m.userData.part.slice(4));
      m.lights=lights;
      lamps.push(m);
    }
    // Remove only the nearer bearing supports for a direct view of the nip,
    // the springs, and the strip in contact with the white guides.
    if(m.userData.part.endsWith('tension · front post')){
      m.solid=m.material;
      m.ghost=m.solid.clone();
      m.ghost.transparent=true;
      m.ghost.opacity=.35;
      m.ghost.depthWrite=false;
    }
    m.cutaway=/^(Guide · x[0-9]+ · front|Drive · front (post|· #6|· Phillips)|Capstan · front|.* tension · front (· #6|· Phillips))/.test(m.userData.part);
    if(m.userData.part.includes(' tension · '))
      m.userData.part=m.userData.part.replace(/^Supply/,'Left').replace(/^Take-up/,'Right');
    else if(m.userData.layer==='motors'||m.userData.layer==='electronics')
      m.userData.part=m.userData.part.replace(/^Supply ·/,'Left reel ·').replace(/^Take-up ·/,'Right reel ·');
  }
  document.querySelectorAll('#detail button').forEach((b,i)=>{
    b.onclick=()=>frameTransport(i);
  });
  $('#play').onclick=()=>play(!running);
  $('#jump').onclick=()=>{
    if(!activeView() && !['Reader','Face','Exterior'].includes(preset)) setView('Motion');
    clock=full ? (turns.find(t=>t>clock+.05) ?? turns[0])-2.1 :
      clock<TURN ? TURN-2.1 : PERIOD-2.1;
    play(true);
  };
  slide.oninput=()=>{
    play(false);
    registered=false;
    clock=+slide.value;
    updateReadout();
  };
  $('#guides').onclick=()=>{
    showGuides=!showGuides;
    set($('#guides'),showGuides);
    update();
  };
  document.addEventListener('visibilitychange',()=>lastTick=null);
  window.addEventListener('keydown',e=>{
    if(e.target.closest('button,input,select,a,summary') || e.ctrlKey || e.metaKey || e.altKey)return;
    const key={g:'RUN',p:'PAUSE',s:'STEP',r:'RESET'}[e.key.toLowerCase()];
    if(key && (full || preset==='Exterior')){
      e.preventDefault();face.flash(key);operate(key);return;
    }
    if(e.code==='Space'){e.preventDefault();play(!running);}
    if(e.key==='ArrowLeft'||e.key==='ArrowRight'){
      e.preventDefault(); play(false);
      registered=false;
      const next=clock+(e.key==='ArrowLeft'?-1:1)/24;
      clock=full ? T.MathUtils.clamp(next,0,duration) : (next+PERIOD)%PERIOD;
    }
  });
  pose();
}

const compact = matchMedia('(max-width:900px)');
function panel(show){
  tray.hidden=!show;
  $('#toggle').setAttribute('aria-expanded',String(show));
}
function update(){
  if(framePending || film) return;
  framePending=true;
  requestAnimationFrame(now=>{
    framePending=false;
    if(running && lastTick!==null){
      const next=clock+Math.min(.4,(now-lastTick)/1000)*Number($('#speed').value);
      clock=full ? Math.min(duration,next) : next%PERIOD;
      if(full && clock>=duration) play(false);
    }
    lastTick=now;
    controls.update();
    const animating=face.pose();
    pose();
    paint();
    if(running || animating) update();
  });
}
function dimensions(){
  const w=area.clientWidth,h=area.clientHeight;
  if(!w || !h) return;
  renderer.setSize(w,h,false);
  const oldAspect=camera.aspect;
  camera.aspect=w/h;
  camera.updateProjectionMatrix();
  if(layoutReady){
    // Keep detail views framed when the parts tray changes the viewport.
    if(preset==='Face' && !distance){
      frameFace(faceZoom);
    }else if(preset==='Motion' && !distance){
      frameTransport(detail);
    }else if(views[preset][4]){
      const scale=Math.min(1.5,oldAspect)/Math.min(1.5,camera.aspect);
      camera.position.sub(controls.target).multiplyScalar(scale).add(controls.target);
    }else fit();
  }
  update();
}
function move(amount){
  if(amount && running) play(false);
  const f=amount/100;
  renderer.shadowMap.needsUpdate=true;
  distance=amount;
  $('#detail').hidden=preset!=='Motion'||!!amount;
  powerViews.hidden=preset!=='Power'||!!amount;
  faceViews.hidden=preset!=='Face'||!!amount||!enabled('front');
  $('#explode').value=amount;
  $('output').textContent=amount+'%';
  for(const m of meshes){
    const dir=m.layer==='sides'?[m.geometry.boundingBox.max.x<.25?-110:110,0,0]:shifts[m.layer];
    if(m.ghost && m!==selected) m.material=preset==='Motion' && !amount ? m.ghost : m.solid;
    if(dir) m.position.copy(vec(...dir)).multiplyScalar(f);
    m.visible=visible(m);
  }
  mirror.visible=mirror.source.visible;
  floor.visible=enabled('base');
  floor.position.y=-.0007-.076*f;
  floor.material.opacity=.75-.52*f;
  if(selected && !selected.visible) choose(null);
  scene.updateMatrixWorld(true);
  update();
}
function viewTo(center, dir, d){
  controls.target.copy(center);
  camera.position.copy(center).addScaledVector(dir,d);
  controls.update();
  update();
}
function fit(only=null){
  const dir=camera.position.clone().sub(controls.target).normalize();
  const box=new T.Box3();
  const targets=only?[only]:meshes.filter(m=>m.visible);
  if(!targets.length) return;
  const corners=[];
  for(const m of targets){
    const b=m.geometry.boundingBox.clone().applyMatrix4(m.matrixWorld);
    box.union(b);
    for(const x of [b.min.x,b.max.x]) for(const y of [b.min.y,b.max.y])
      for(const z of [b.min.z,b.max.z]) corners.push(new T.Vector3(x,y,z));
  }
  const center=box.getCenter(new T.Vector3());
  const right=new T.Vector3().crossVectors(camera.up,dir).normalize();
  const up=new T.Vector3().crossVectors(dir,right);
  const tan=Math.tan(camera.fov*Math.PI/360);
  let d=.06;
  for(const p of corners){
    p.sub(center);
    d=Math.max(d, p.dot(dir)+1.14*Math.max(Math.abs(p.dot(right))/camera.aspect, Math.abs(p.dot(up)))/tan);
  }
  viewTo(center,dir,d);
}
function setView(name){
  if(name==='Face' && !full) sequence(true);
  preset=name;
  if(face) face.hover(null);
  help.textContent=name==='Face' ? 'Tap a key · Drag the dial · Shift-click to inspect' : hint;
  detail=0;
  choose(null);
  const [hide, offset, title, desc, target, span]=views[name];
  Object.keys(groups).forEach(k=>set(buttons[k],k!=='adapter' && !hide.includes(k)));
  const names=Object.keys(views);
  names.forEach(k=>set(viewButtons[k],k===name));
  for(const m of meshes) m.removed=false;
  const number=n=>String(n).padStart(2,'0');
  $('#caption span').textContent='View '+number(names.indexOf(name)+1)+' / '+number(names.length);
  $('#caption b').textContent=title;
  $('#caption p').textContent=desc;
  move(name==='Exploded'?100:0);
  const dir=vec(...offset).normalize();
  if(name==='Face'){
    frameFace();
  }else if(name==='Power'){
    powerCamera(0);
  }else if(name==='Motion'){
    frameTransport(0);
  }else if(target){
    viewTo(vec(...target),dir,span/(2*Math.tan(camera.fov*Math.PI/360)*Math.min(1.5,camera.aspect)));
  }else{
    viewTo(vec(245,100,150),dir,1);
    fit();
  }
}
function choose(m){
  if(selected){
    selected.material.dispose();
    selected.material=original;
  }
  selected=m;
  info.hidden=!m;
  tip.hidden=true;
  if(m){
    original=m.material;
    m.material=original.clone();
    m.material.color.set(0xf27229);
    m.material.emissive.set(0xa03c06);
    m.material.emissiveIntensity=.66;
    $('#selection b').textContent=m.userData.part;
  }
  update();
}
function pick(e){
  const rect=area.getBoundingClientRect();
  ray.setFromCamera({x:2*(e.clientX-rect.left)/rect.width-1,y:1-2*(e.clientY-rect.top)/rect.height},camera);
  const hits=ray.intersectObjects(meshes.filter(m=>m.visible),false);
  // Allow a reel or the mirror to be selected through the two transparent windows.
  return hits.find(hit=>!['clear','smoke'].includes(hit.object.material.name))?.object || hits[0]?.object;
}
// Link installed purchases to a view that exposes them. Consumables and
// spares have no individual camera target.
const purchases=[
  [/PCF8574/,'Face',3], [/momentary button/,'Face',1],
  [/rotary encoder|6 mm knob/,'Face',2], [/yellow 5 mm LEDs/,'Face',0],
  [/Adafruit 352/,'Power',2], [/panel jack|DPST rocker/,'Power',1],
  [/PowerBlock/,'Controller'], [/USB-C converter|Power wiring/,'Power',0],
  [/NEMA 17|motor bracket|5 mm hub|5 to 8 mm|A4988|protoboard|capacitors/,'Rear drive'],
  [/608-ZZ|8 mm shafts|#9 O-rings|acetal rod/,'Paper path'],
  [/assorted springs|optical slot sensor/,'Motion',1],
  [/camera|mirror|Mini3/,'Reader'], [/poplar plywood|poplar cleats/,'Exploded'],
  [/walnut plywood|smoke gray/,'Exterior'], [/edge banding/,'Edging'],
  [/vinyl decal|cream white/i,'Face',0]
];
function locatePart({Part:name,Budget:budget}){
  const target=purchases.find(([pattern])=>pattern.test(name)) ||
    (budget==='Finish' ? [null,'Exterior',0] : null);
  if(!target) return null;
  const [,view,detail]=target;
  return ()=>{
    if(compact.matches) panel(false);
    setView(view);
    if(view==='Face') faceCamera(detail);
    if(view==='Power') powerCamera(detail);
    if(view==='Motion') frameTransport(detail);
  };
}
function listen(){
  for(const [name] of Object.entries(views)){
    const b=document.createElement('button');
    b.textContent=name;
    b.onclick=()=>setView(name);
    viewButtons[name]=b;
    $('#views').append(b);
  }
  for(const [key, title] of Object.entries(groups)){
    const b=document.createElement('button');
    buttons[key]=b;
    b.textContent=title;
    b.onclick=()=>{
      set(b,!enabled(key));
      if(enabled(key)) meshes.filter(m=>m.layer===key).forEach(m=>m.removed=false);
      move(distance);
    };
    $('#parts').append(b);
  }
  setupCatalog(tray,locatePart);
  $('#all').onclick=()=>{
    choose(null);
    Object.values(buttons).forEach(b=>set(b,true));
    meshes.forEach(m=>m.removed=false);
    move(distance);
    fit();
  };
  $('#toggle').onclick=()=>panel(tray.hidden);
  $('#close').onclick=()=>panel(false);
  compact.onchange=()=>panel(!compact.matches);
  $('#explode').oninput=e=>{
    move(+e.target.value);
    fit();
  };
  $('#reset').onclick=()=>setView(preset);
  $('#fit').onclick=()=>fit();
  $('#clear').onclick=()=>choose(null);
  $('#focus').onclick=()=>fit(selected);
  $('#hide').onclick=()=>{
    selected.removed=true;
    move(distance);
  };
  function zoom(k){
    const delta=camera.position.clone().sub(controls.target);
    viewTo(controls.target,delta.clone().normalize(),delta.length()*k);
  }
  $('#in').onclick=()=>zoom(.78);
  $('#out').onclick=()=>zoom(1/.78);
  const canvas=renderer.domElement;
  let start, hover=false;
  canvas.addEventListener('pointerdown',e=>{
    start=[e.clientX,e.clientY];
    tip.hidden=true;
    if(compact.matches) panel(false);
  });
  canvas.addEventListener('pointerup',e=>{
    if(start && e.button===0 && Math.hypot(e.clientX-start[0],e.clientY-start[1])<4)
      choose(pick(e));
    start=null;
  });
  canvas.addEventListener('pointerleave',()=>{tip.hidden=true;face.hover(null);});
  canvas.addEventListener('pointermove',e=>{
    if(e.buttons || e.pointerType==='touch' || hover) return;
    hover=true;
    requestAnimationFrame(()=>{
      hover=false;
      const hit=pick(e);
      const label=face.hover(e,hit);
      tip.hidden=!hit && !label;
      if(hit || label){
        tip.textContent=label || hit.userData.part;
        tip.style.left=Math.max(4,Math.min(e.offsetX+15,area.clientWidth-tip.offsetWidth-6))+'px';
        tip.style.top=Math.max(5,e.offsetY-tip.offsetHeight-12)+'px';
      }
    });
  });
  window.addEventListener('keydown',e=>{
    if(e.key==='Escape'){choose(null);if(compact.matches)panel(false);}
  });
  if(matchMedia('(pointer:coarse)').matches) $('#help').textContent='Drag to rotate · Pinch to zoom · Tap a part';
}
function setup(){
  renderer=new T.WebGLRenderer({antialias:true,alpha:true});
  renderer.setPixelRatio(Math.min(devicePixelRatio,2));
  renderer.toneMapping=T.NeutralToneMapping;
  renderer.toneMappingExposure=.82;
  renderer.shadowMap.enabled=true;
  renderer.shadowMap.autoUpdate=false;
  renderer.shadowMap.type=T.PCFSoftShadowMap;
  area.append(renderer.domElement);
  renderer.domElement.setAttribute('aria-label','Orbit the Turing 01 assembly');
  camera=new T.PerspectiveCamera(24,1,.012,10);
  camera.position.z=1;
  controls=new OrbitControls(camera,renderer.domElement);
  controls.minDistance=.042;
  controls.maxDistance=6;
  controls.zoomSpeed=1.2;
  controls.addEventListener('change',update);
  scene=new T.Scene();
  const pmrem=new T.PMREMGenerator(renderer);
  const room=new RoomEnvironment();
  scene.environment=pmrem.fromScene(room,.025).texture;
  scene.environmentIntensity=.43;
  room.dispose();pmrem.dispose();
  scene.add(new T.HemisphereLight(0xfffafa,0xffeed9,.97));
  const key=new T.DirectionalLight(0xfff4e0,1.94);
  key.position.set(-.42,1.03,.65);
  key.target.position.copy(vec(245,90,150));
  key.castShadow=true;
  key.shadow.mapSize.set(1024,1024);
  Object.assign(key.shadow.camera,{left:-.48,right:.48,top:.5,bottom:-.5,near:.28,far:2.4});
  key.shadow.bias=-.00013;
  key.shadow.normalBias=.00028;
  scene.add(key,key.target);
  const fill=new T.DirectionalLight(0xe6f3ff,.77);
  fill.position.set(1,.1,.45);
  scene.add(fill);
  // Soft contact under the machine without occluding the view from below.
  const c=document.createElement('canvas');
  c.width=512;c.height=300;
  const ctx=c.getContext('2d');
  ctx.filter='blur(20px)';
  ctx.fillStyle='#42352288';
  ctx.fillRect(47,57,418,186);
  floor=new T.Mesh(new T.PlaneGeometry(.6,.37),new T.MeshBasicMaterial({
    map:new T.CanvasTexture(c),transparent:true,depthWrite:false}));
  floor.rotation.x=-Math.PI/2;
  floor.position.copy(vec(245,110,0));
  scene.add(floor);
}
function poplarGrain(){
  // Narrow, gently curving fibers, in the same direction on adjacent panels.
  const width=512, height=1024, pixels=new Uint8Array(4*width*height);
  let seed=42;
  const random=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
  const color=Array.from({length:height},()=>random());
  for(let y=0;y<height;y++) for(let x=0;x<width;x++){
    const row=y+2.1*Math.sin(y*.015+x*.01)+1.8*Math.sin(y*.06-x*.025);
    const i=Math.floor(row), q=row-i;
    const a=(1-q)*color[i&1023]+q*color[(i+1)&1023];
    const grain=241+18*(a-.5)+6*(random()-.5)+4*Math.sin(row*.132);
    const k=4*(x+width*y);
    pixels[k]=Math.min(grain,255);
    pixels[k+1]=Math.min(255,grain+8*(a-.5));
    pixels[k+2]=Math.min(255,grain+12*(a-.5));
    pixels[k+3]=255;
  }
  const map=new T.DataTexture(pixels,width,height);
  map.wrapS=map.wrapT=T.RepeatWrapping;
  map.generateMipmaps=true;
  map.minFilter=T.LinearMipMapLinearFilter;
  map.magFilter=T.LinearFilter;
  map.needsUpdate=true;
  return map;
}
async function init(){
  panel(false);
  const bytes=Uint8Array.from(atob($('#model').textContent), c=>c.charCodeAt(0));
  const stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('deflate'));
  const data=await new Response(stream).arrayBuffer();
  const gltf=await new GLTFLoader().parseAsync(data,'');
  setup();
  scene.add(gltf.scene);
  const grain=poplarGrain();
  gltf.scene.traverse(m=>{
    if(!m.isMesh) return;
    const {layer,part}=m.userData;
    m.layer=layer==='reels'&&part.includes('female')?'covers':layer;
    m.geometry.computeBoundingBox();
    if(['wood','ply'].includes(m.material.name)){
      const {position:p, normal:n}=m.geometry.attributes;
      const uv=new Float32Array(2*p.count);
      for(let i=0;i<p.count;i++){
        uv[2*i]=Math.abs(n.getX(i))>.8 ? -2*p.getZ(i) : 2*p.getX(i);
        uv[2*i+1]=Math.abs(n.getY(i))>.8 ? -3*p.getZ(i) : 3*p.getY(i);
      }
      m.geometry.setAttribute('uv',new T.BufferAttribute(uv,2));
      m.material.map=grain;
    }
    if(m.material.map && ['walnutPly','walnutEdge'].includes(m.material.name))
      m.material.map.anisotropy=Math.min(renderer.capabilities.getMaxAnisotropy(),8);
    m.castShadow=!m.material.transparent;
    m.receiveShadow=true;
    if(m.material.transparent) m.material.depthWrite=false;
    if(m.material.name==='smoke') m.material.opacity=.28;
    // Show the dark hub through the clear encoder grip, as in the studio views.
    if(m.material.name==='knob') m.material.opacity=.17;
    if(m.material.name==='lit') m.material.emissiveIntensity=2;
    meshes.push(m);
  });
  // Reflect exactly the same web geometry used in the model. The mirror face is y+z=126 mm.
  mirror=new Reflector(new T.PlaneGeometry(.1,.017),{color:0x888888,textureWidth:1536,textureHeight:1024,multisample:0});
  mirror.position.copy(vec(245,52.976,72.976));
  mirror.rotation.x=Math.PI/4;
  mirror.source=meshes.find(m=>m.material.name==='mirror');
  scene.add(mirror);
  listen();
  player();
  dimensions();
  const routes={'#power':'Power','#adapter':'Power','#panel':'Power','#controller':'Controller','#face':'Face','#parts':'Face','#motion':'Motion','#exterior':'Exterior','#edging':'Edging'};
  function navigate(){
    const view=routes[location.hash] || 'Motion';
    setView(view);
    if(location.hash==='#adapter') powerCamera(2);
    if(location.hash==='#panel') powerCamera(1);
    if(location.hash==='#parts'){
      panel(true);
      $('#purchases-tab').click();
    }
    return view;
  }
  const startView=navigate();
  if(!film) window.addEventListener('hashchange',navigate);
  if(film){
    // Deterministic frames for render-motion.py, using the live 3D rig.
    const out=document.createElement('canvas');
    out.width=area.clientWidth;out.height=area.clientHeight;
    const ctx=out.getContext('2d');
    window.motionFrame=(time,pair=false)=>{
      clock=time;
      pose();
      if(pair){
        mirror.visible=false;
        pairFrame(out,renderer,scene,camera,state);
        return out.toDataURL('image/jpeg',.965).split(',')[1];
      }
      paint();
      ctx.fillStyle='#efede6';
      ctx.fillRect(0,0,out.width,out.height);
      ctx.drawImage(renderer.domElement,0,0);
      ctx.drawImage(hud,0,0);
      return out.toDataURL('image/jpeg',.965).split(',')[1];
    };
  }else play(startView==='Motion' && !matchMedia('(prefers-reduced-motion:reduce)').matches);
  const resize=new ResizeObserver(dimensions);
  resize.observe(area);
  $('#status').hidden=true;
  requestAnimationFrame(()=>layoutReady=true);
}
init().catch(err=>{
  console.error(err);
  $('#status').textContent='The viewer needs a modern browser with WebGL 2 enabled. You can also open the PNG views or import Turing-01.glb into a 3D application.';
});
