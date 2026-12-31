// Screen-space annotations anchored to the actual x / depth / height datums.
// Reel and roller rotation markers follow their respective shaft angles.
import * as T from 'three';

const orange='#b8451d', teal='#006c64', ink='#252e2c', paper='#fffdf6';
const temp=new T.Vector3();
export function makeOverlay(canvas){
  const c=canvas.getContext('2d');
  function label(text,x,y,size,weight,color,align='center'){
    c.textAlign=align;
    c.textBaseline='middle';
    c.font=weight+' '+size+'px Arial,sans-serif';
    c.fillStyle=color;
    c.fillText(text,x,y);
  }
  function line(x,y,u,v,color,width){
    c.beginPath();c.moveTo(x,y);c.lineTo(u,v);
    c.strokeStyle=color;c.lineWidth=width;c.stroke();
  }
  function box(x,y,w,h,r,color){
    c.beginPath();c.roundRect(x,y,w,h,r);c.fillStyle=color;c.fill();
  }
  function dot(x,y,r,color){
    c.beginPath();c.arc(x,y,r,0,2*Math.PI);c.fillStyle=color;c.fill();
  }
  function arrow(x,y,u,v,size,color){
    const a=Math.atan2(v-y,u-x);
    c.save();c.translate(u,v);c.rotate(a);
    c.beginPath();c.moveTo(size*.25,0);c.lineTo(-size,size*.77);c.lineTo(-size,-size*.77);
    c.closePath();c.fillStyle=color;c.fill();c.restore();
  }
  function dial(i,state,x,y,r,zoom){
    const left=!i, high=state.heights[i], slack=high>80, tight=high<78;
    const color=slack?teal:tight?orange:ink;
    const id=left?'LEFT':'RIGHT';
    const value=slack?'Slack':tight?'Tension':'Centred';
    const a=left?'left':'right';
    const w=Math.max(114*zoom,r);
    box(left?x:x-w,y,w,4*zoom,2*zoom,'#ccc8bb');
    const origin=left?x:x-w;
    const p=origin+(high-60)/37*w;
    line(origin+w*19/37,y-3*zoom,origin+w*19/37,y+7*zoom,ink,1.5*zoom);
    dot(p,y+2*zoom,6*zoom,paper);dot(p,y+2*zoom,4.5*zoom,color);
    label(id+' ROLLER   '+high.toFixed(1)+' mm',x,y-17*zoom,12*zoom,700,ink,a);
    label(value,x,y+21*zoom,14*zoom,700,color,a);
  }
  return function draw(state,camera,flags){
    const {w,h,pixel,film,show,reels,covers,rollers,feed,visible}=flags;
    if(canvas.width!==Math.round(w*pixel) || canvas.height!==Math.round(h*pixel)){
      canvas.width=Math.round(w*pixel);canvas.height=Math.round(h*pixel);
    }
    c.setTransform(pixel,0,0,pixel,0,0);c.clearRect(0,0,w,h);
    if(!show || !state.guides) return;
    const zoom=Math.min(1.45,Math.max(.8,Math.min(w/980,h/600)));
    const pos=(x,y,z)=>{
      temp.set(.001*x,.001*z,-.001*y).project(camera);
      return [(1+temp.x)*w/2,(1-temp.y)*h/2];
    };
    const small=w<620, forward=state.direction>0;
    c.lineCap='round';c.lineJoin='round';
    function rotor(x,y,z,r,phase,ccw,color,kind){
      const [cx,cy]=pos(x,y,z);
      const at=(a,scale=1)=>pos(x+Math.cos(a)*r*scale,y,z+Math.sin(a)*r*scale);
      const radius=Math.abs(at(0)[0]-cx);
      if(radius<6 || radius>Math.min(w,h)*.62) return;
      // The painted reference dot keeps moving with the actual wheel.
      const [u,v]=at(phase);
      const a=kind==='reel'?4.6:3.1;
      dot(u,v,(a+1.5)*zoom,paper);dot(u,v,a*zoom,color);
      if(kind==='reel' && radius>25){
        const sense=ccw?1:-1;
        const end=Math.PI/2+sense*.65, start=end-sense*1.3;
        c.beginPath();
        for(let k=0;k<=24;k++) c.lineTo(...at(start+(end-start)*k/24,.82));
        c.lineWidth=5.5*zoom;c.strokeStyle=paper;c.stroke();
        c.lineWidth=2.8*zoom;c.strokeStyle=color;c.stroke();
        arrow(...at(end-sense*.12,.82),...at(end,.82),7*zoom,color);
      }
    }
    if(visible){
      for(let i=0;i<2;i++){
        const left=i===0, supply=forward===left;
        const x=left?133:357, roller=left?83:407;
        const color=supply?orange:teal;
        if(reels){
          const [cx,cy]=pos(x,38,191);
          const radius=Math.abs(pos(x+59,38,191)[0]-cx);
          rotor(x,covers?38:102,191,55,state.reels[i]+.6,forward,color,'reel');
          if(radius>27 && radius<.45*w){
            const sz=Math.min(zoom, radius/45);
            const text=supply?'SUPPLY':'TAKE-UP';
            const bw=sz*76,bh=sz*24;
            box(cx-bw/2,cy-bh/2,bw,bh,5*sz,color);
            label(text,cx,cy+.7*sz,12.5*sz,700,paper);
          }
        }
        if(rollers){
          const z=state.heights[i], xx=roller+(left?-21:21);
          const upper=pos(xx,27,97), lower=pos(xx,27,60);
          const [u,v]=pos(xx,27,z);
          const center=pos(xx,27,79);
          const status=z>80?teal:z<78?orange:ink;
          line(...lower,...upper,'#fffdf6e0',6*zoom);
          line(...lower,...upper,'#888375',2*zoom);
          line(center[0]-4*zoom,center[1],center[0]+4*zoom,center[1],ink,1.7*zoom);
          dot(u,v,5.5*zoom,paper); dot(u,v,3.95*zoom,status);
          rotor(roller,41,z,12.45,state.rollers[i],!forward,ink,'dancer');
          const [ax,ay]=pos(roller,12,z);
          c.strokeStyle=status;c.lineWidth=2*zoom;c.beginPath();c.arc(ax,ay,Math.max(5,Math.abs(pos(roller+5,12,z)[0]-ax)),0,2*Math.PI);c.stroke();
          if(!small){
            const [fx,fy]=pos(roller,18,23);
            const sz=Math.min(zoom,Math.abs(upper[1]-lower[1])/46);
            if(sz>.53){
              const word=z>80?'Slack':z<78?'Tension':'Centred';
              box(fx-36*sz,fy-11*sz,72*sz,22*sz,4*sz,'#fffcf4f5');
              label(word,fx,fy+.6*sz,13*sz,700,status);
            }
          }
        }
      }
      if(feed){
        rotor(164,45,45,6.6,state.capstan,!forward,orange,'capstan');
        rotor(164,48,64,9.6,state.pinch,forward,ink,'pinch');
      }
    }
    if(film){
      const pad=26*zoom;
      box(0,0,w,51*zoom,0,paper);
      box(0,h-88*zoom,w,88*zoom,0,paper);
      label('TURING   01',pad,26*zoom,18*zoom,800,ink,'left');
      for(const [i,color] of ['#ba3e19','#f06122','#efae28'].entries())
        box(pad+114*zoom,19*zoom+i*5*zoom,55*zoom,5*zoom,0,color);
      const heading=state.settled?'REELS CHANGING ROLES':forward?'FORWARD   →':'←   REVERSE';
      label(heading,w/2,26*zoom,16*zoom,700,forward?orange:teal);
      label('BB(2)    /    ROW '+String(state.row).padStart(2,'0'),w-pad,26*zoom,14*zoom,700,ink,'right');
      dial(0,state,pad,h-46*zoom,w*.165,zoom);
      dial(1,state,w-pad,h-46*zoom,w*.165,zoom);
      const title=state.settled?'The drive stops before reversing':forward?'Left reel pays out. Right reel winds.':'Right reel pays out. Left reel winds.';
      const text=state.settled?'The springs return both rollers toward centre.':'Slack lifts a roller. More tension pulls it down.';
      label(title,w/2,h-58*zoom,17*zoom,700,ink);
      label(text,w/2,h-32*zoom,14*zoom,400,'#51554e');
      box(0,h-4*zoom,w*state.time/18,4*zoom,0,forward?orange:teal);
    }
  };
}

// Synchronized close-ups for the slow-motion clip. Both cameras use the
// same physical clock, with the front bearing supports shown translucent.
export function pairFrame(out,renderer,scene,source,state){
  const c=out.getContext('2d'), w=out.width, h=out.height;
  c.clearRect(0,0,w,h);
  const camera=source.clone();
  camera.aspect=.8;
  camera.updateProjectionMatrix();
  renderer.setScissorTest(true);
  for(let i=0;i<2;i++){
    const left=i===0, x=left?83:407, sign=left?-1:1;
    const supply=(state.direction===1)===left;
    const center=new T.Vector3(x*.001,.072,-.067);
    camera.position.set(.27*sign,.41,1).normalize().multiplyScalar(.415).add(center);
    camera.lookAt(center);
    renderer.setViewport(i*640,0,640,800);
    renderer.setScissor(i*640,0,640,800);
    renderer.shadowMap.needsUpdate=left;
    renderer.render(scene,camera);
    const update=new T.Vector3();
    const pos=(u,z,d=12)=>{
      update.set(u*.001,z*.001,-d*.001).project(camera);
      return [i*640+320*(1+update.x),400*(1-update.y)];
    };
    const z=state.heights[i], color=z<78?orange:z>80?teal:ink;
    const dot=(a,b,r,col)=>{
      c.fillStyle=col;c.beginPath();c.arc(a,b,r,0,Math.PI*2);c.fill();
    };
    function text(s,x,y,size,col,weight=700){
      c.textAlign='center';c.font=weight+' '+size+'px Arial,sans-serif';
      c.fillStyle=col;c.fillText(s,x,y);
    }
    const dx=i*640+320;
    const ax=x+sign*22;
    c.beginPath();c.moveTo(...pos(ax,60));c.lineTo(...pos(ax,97));
    c.lineCap='round';c.lineWidth=9;c.strokeStyle=paper;c.stroke();
    c.lineWidth=3;c.strokeStyle='#928b7b';c.stroke();
    const [tx,ty]=pos(ax,79);
    c.lineWidth=2;c.beginPath();c.moveTo(tx-8,ty);c.lineTo(tx+8,ty);c.stroke();
    dot(...pos(ax,z),10,paper);dot(...pos(ax,z),7,color);
    const angle=state.rollers[i];
    dot(...pos(x+12.6*Math.cos(angle),z+12.6*Math.sin(angle),41),7,paper);
    dot(...pos(x+12.6*Math.cos(angle),z+12.6*Math.sin(angle),41),4.5,ink);
    c.beginPath();c.arc(...pos(x,z),20,0,2*Math.PI);
    c.lineWidth=3;c.strokeStyle=color;c.stroke();
    c.fillStyle=paper;c.fillRect(i*640,0,640,94);c.fillRect(i*640,675,640,125);
    const title=(left?'LEFT':'RIGHT')+' ROLLER';
    text(title,dx,39,22,ink);
    const role=state.settled?'Reels changing roles':supply?'Supply reel':'Take-up reel';
    text(role,dx,69,19,state.settled?ink:supply?orange:teal);
    const load=z<78?'More tension':z>80?'Taking up slack':'Near centre';
    text(load+'   ·   '+z.toFixed(1)+' mm',dx,716,22,color);
  }
  renderer.setScissorTest(false);
  renderer.setViewport(0,0,w,h);
  c.globalCompositeOperation='destination-over';
  c.drawImage(renderer.domElement,0,0);
  c.fillStyle='#edeae3';c.fillRect(0,0,w,h);
  c.globalCompositeOperation='source-over';
  c.fillStyle='#dbd7cc';c.fillRect(639,12,2,712);
  c.fillStyle=ink;c.fillRect(0,744,w,56);
  c.textAlign='center';c.fillStyle=paper;c.font='bold 20px Arial,sans-serif';
  c.fillText(state.settled?'Stopped at row 44':state.direction>0?'Forward   →':'←   Reverse',640,779);
  c.font='16px Arial,sans-serif';c.textAlign='left';c.fillText('TURING  01     /     SPRING ROLLERS',26,778);
  c.textAlign='right';c.fillText('½× speed     /     Illustrative motor lag',1254,778);
}
