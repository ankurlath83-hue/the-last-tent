// ==================== THE HAUNTING: things that are not there ====================
const H={n:null,k:0,q:0,dk:1,sw:0,fear:0,mx:null,o:null,cl:{},cur:'',x:0,y:0,yaw:0,on:false,next:40,close:0,fs:0,st:[],still:0,hid:0,last:'',fv:0,sh:0};
const dreadEl=$('#dread');
function hauntBody(){if(H.o)return true;const b=PARK?men[0]:LAB?axo:MIR?ref:ASY?pup:clown;if(!b||!b.o)return false;const o=skClone(b.o);o.traverse(m=>{if(!m.isMesh)return;m.frustumCulled=false;const a=m.material,q=a.clone();q.onBeforeCompile=a.onBeforeCompile;q.clippingPlanes=null;if(LAB&&q.color)q.color.set(0x5a3038);m.material=q;m.castShadow=false});o.visible=false;o.rotation.set(0,0,0);scene.add(o);o.traverse(m=>{const q=b.bind&&b.bind[m.name];if(q&&m.isBone){m.position.copy(q[0]);m.quaternion.copy(q[1]);m.scale.copy(q[2])}});H.o=o;H.mx=new THREE.AnimationMixer(o);for(const n in b.a)H.cl[n]=b.a[n].getClip();return true}
function hauntPose(...w){const n=w.find(n=>H.cl[n])||Object.keys(H.cl)[0];H.mx.stopAllAction();const a=H.mx.clipAction(H.cl[n]);a.reset().play();a.time=rnd(0,a.getClip().duration);H.mx.update(0);return a}
function hauntAt(x,y,v=true){H.z=0;H.x=x;H.y=y;H.yaw=Math.atan2(P.y-y,P.x-x);H.on=v;H.o.visible=v;H.o.position.set(x,0,-y);H.o.rotation.y=H.yaw}
const hauntOff=()=>{H.on=false;if(H.o)H.o.visible=false};
const hauntEnd=(t)=>{H.n=null;hauntOff();H.next=t??(S.sc?rnd(80,130):rnd(26,46));H.last=H.k};
const hNear=()=>voHunters().concat(PARK&&men?men:[],!PARK&&!LAB&&!AR2?[spd]:[]).reduce((m,b)=>Math.min(m,b&&b.o&&b.o.visible?b.to(P.x,P.y):99),99);
const calm=()=>!voHunt()&&!G.black&&!(ARR?G.intro||G.fin:MIR?G.bk||G.hT>0||G.fin||G.rk==='out'||G.rk==='loose':ASY?G.f||G.td||inJ(P.x,P.y):LAB?G.gen||G.call:PARK?G.gen:G.gen||G.ss===1||G.ss===2||G.ps);
function hauntSpot(d0,d1,wide){for(let i=0;i<26;i++){const a=P.yaw+rnd(-wide,wide),d=rnd(d0,d1),x=P.x+Math.cos(a)*d,y=P.y+Math.sin(a)*d;if(room(x,y)>.42&&sees(P.x,P.y,x,y))return[x,y]}return null}
const back=(d,s=.4)=>({x:P.x-Math.cos(P.yaw+rnd(-s,s))*d,y:P.y-Math.sin(P.yaw+rnd(-s,s))*d,z:1.2});
function hauntPick(){const L=[];if(P.hide){if(H.hid>2.5&&H.hid<9)L.push('slats');else return false}else{L.push('steps','figure','figure');if(S.sc!==1&&G.time-H.close>95&&P.torch&&(!AR2||P.bat>.15))L.push('face','face')}
 const k=L.filter(n=>n!==H.last)[0]?L.filter(n=>n!==H.last):L;H.k=k[Math.random()*k.length|0];return hauntStart(H.k)}
function hauntStart(k){if(!hauntBody())return false;H.k=k;H.q=0;H.see=0;H.go=0;
 if(k==='figure'){const p=hauntSpot(6.5,11,.55);if(!p)return false;H.p=p}
 if(k==='slats'){const c=Math.cos(P.yaw),s=Math.sin(P.yaw);if(room(P.x+c*1.25,P.y+s*1.25)<.2)return false;const w=ASY?2.3:MIR?1.65:1.3;H.c=[P.x+c*w,P.y+s*w,-s,c];H.sd=Math.random()<.5?1:-1}
 if(k==='steps'){H.st=[];H.fs=P.step;H.still=0;H.did=0}
 H.n=k;return true}
function haunt(dt){if(G.time<1){H.n=null;H.close=-60;H.next=S.sc?55:rnd(20,28);hauntOff();H.dk=1;H.fear=0}
 const d=hNear(),hunt=!!voHunt();H.fear=lerp(H.fear,hunt?1:clamp(1.15-d/13,0,.8),1-Math.exp(-dt*(hunt?3:.8)));H.hid=P.hide?H.hid+dt:0;
 if(!H.n){if(H.dk<1)H.dk=Math.min(1,H.dk+dt*4);H.next-=dt*(moving()>.4||P.hide?1:.45);if(H.next<0&&G.time>14){if(calm()&&d>8.5&&hauntPick())return;H.next=3}return}
 H.q+=dt;const q=H.q;H.mx.update(dt);if(H.on){H.yaw=H.k==='face'?P.yaw+Math.PI:Math.atan2(P.y-H.y,P.x-H.x);H.o.rotation.y=H.yaw}
 // something real is coming: stop pretending
 if((hunt||d<6)&&!(H.k==='face'&&q>1.7)){H.dk=1;return hauntEnd(20)}
 if(H.k==='figure'){if(q<.34){H.dk=.12;return}if(!H.on&&!H.see){hauntPose('Idle','Stand');hauntAt(...H.p);H.see=.001;play('creak',.7,.7,{x:H.x,y:H.y})}
  if(!H.go){H.dk=lerp(H.dk,1,.2);const l=hyp(H.x-P.x,H.y-P.y);if(inView(H.x,H.y)&&sees(P.x,P.y,H.x,H.y))H.see+=dt;if(l<5||H.see>3.4||q>13||P.hide){H.go=q;play('sc_gone',.8,1,{x:H.x,y:H.y})}}
  else{H.dk=q-H.go>.95&&q-H.go<1.35?.06:lerp(H.dk,1,.15);if(q-H.go>1.1)hauntOff();if(q-H.go>1.5){H.go=0;if(H.see>1)play('pr_whis1',.6,1,back(1));hauntEnd()}}}
 else if(H.k==='steps'){if(P.hide)return hauntEnd(12);const r=back(2.1);if(moving()>.5){H.still=0;if(P.step<H.fs)H.st.push(q+.34)}else H.still+=dt;H.fs=P.step;while(H.st[0]<q){H.st.shift();play('step',.62,.74,r)}
  if(H.still>.55&&!H.did&&q>2){H.did=1;play('step',.7,.7,back(1.5));H.st=[q+.75]}if(H.still>1.7&&H.did===1){H.did=2;play('pr_whis2',.9,.92,back(.7))}if(q>11||H.did===2&&H.still>3)hauntEnd()}
 else if(H.k==='slats'){const[x,y,nx,ny]=H.c,u=q<1.5?lerp(-1.6,0,sm(q/1.5)):q<2.7?0:lerp(0,1.8,sm(clamp((q-2.7)/1.3,0,1)));if(!P.hide){hauntEnd(30);return}
  if(!H.on){hauntPose('Walk','Glide','Idle','Stand');play('cstep',.7,.8,{x,y});play('drag',.6,.8,{x,y})}hauntAt(x+nx*u*H.sd,y+ny*u*H.sd);if(q>1.5&&q<2.7){H.o.position.x+=(P.x-x)*.16*sm((q-1.5)/.5);H.o.position.z-=(P.y-y)*.16*sm((q-1.5)/.5);if(!H.see){H.see=1;play('sc_stab',.35,.55);play('pr_near2',.7,.8,{x,y})}}else H.o.rotation.y=H.yaw=Math.atan2(ny*H.sd,nx*H.sd);if(q>4)hauntEnd()}
 else if(H.k==='face'){if(P.hide&&q<2.35){H.dk=1;return hauntEnd(25)} // the light dies. silence. then it comes back
  if(q<.5)H.dk=q%.25<.12?.25:.8;else if(q<2.35){H.dk=.02;if(H.see<1){H.see=1;play('click',1,.6);play('buzz',.4,.6)}if(q>1.2&&H.see<2){H.see=2;play('pr_whis1',1,.95,back(.6))}}
  else if(q<3.0){if(H.see<3){H.see=3;H.close=G.time;let p=null;for(const l of[1.55,1.3,1.1]){const x=P.x+Math.cos(P.yaw)*l,y=P.y+Math.sin(P.yaw)*l;if(room(x,y)>.12){p=[x,y];break}}if(!p){H.dk=1;play('slam',.9,.7,back(1.5));return hauntEnd(25)}
    const a=hauntPose('Attack','Reach','Roar','Alarm','Idle');a.time=a.getClip().duration*.35;hauntAt(...p);play('sc_stab',1);H.sh=1;if(navigator.vibrate)navigator.vibrate([90,30,60])}
   H.dk=1;let hd=null;H.o.traverse(m=>{if(m.isBone&&m.name==='Head')hd=m});if(hd){H.o.updateMatrixWorld(true);hd.getWorldPosition(v3);const a=Math.atan2(-v3.z-H.y,v3.x-H.x),r_=hyp(v3.x-H.x,-v3.z-H.y);H.hx=v3.x;H.hy=-v3.z;H.hz=v3.y;const tx=P.x+Math.cos(P.yaw)*.92,ty=P.y+Math.sin(P.yaw)*.92,e=1-Math.exp(-dt*14);H.x+=(tx-v3.x)*e;H.y+=(ty+v3.z)*e;H.z=(H.z||0)+(1.5+Math.sin(P.pitch)*.9-v3.y)*e;H.o.position.set(H.x,H.z,-H.y)}const l=hyp(P.x-H.x,P.y-H.y);if(!hd&&l>1.05){H.x+=(P.x-H.x)/l*dt*.8;H.y+=(P.y-H.y)/l*dt*.8;H.o.position.set(H.x,0,-H.y)}}
  else if(q<3.55){H.dk=.02;hauntOff()}else{H.dk=lerp(H.dk,1,.06);if(q>4.3){play('heart',1);hauntEnd()}}}}
// what the eyes do. Runs after the camera and the lights are set, before the picture is drawn
function scareLook(dt){const pl=G.mode==='play'&&!G.win,o=G.over&&!G.win&&G.mode!=='title';H.fv=lerp(H.fv,pl&&!o?H.fear:0,1-Math.exp(-dt*2.5));H.sh=Math.max(0,H.sh-dt*1.6);
 if(!pl&&!o||G.mode==='title'){dreadEl.style.opacity=0;loop('sc_dread',0);if(H.on&&G.mode==='title')hauntOff();return}
 let sh=H.sh*H.sh*.035,k=pl?H.dk:1;const hb=Math.pow(.5+.5*Math.sin(T0*(4+H.fv*5)),6);
 if(o){const t=G.over;if(t<1.7){sh=.05*Math.exp(-t*1.1);cam.fov*=lerp(1,.82,sm(clamp((t-.18)/.5,0,1)));if(!S.fl)k=t>.42&&t<.5||t>.86&&t<.96?.12:1;cam.rotation.z+=.10*Math.sin(t*9)*Math.exp(-t*1.5)}dreadEl.style.opacity=.9}
 else{if(!P.hide){cam.position.y+=Math.sin(T0*1.9)*.010*(1+H.fv);if(S.bob){cam.rotation.z+=Math.sin(T0*.9)*.007+Math.sin(T0*2.3)*.012*H.fv;cam.rotation.x+=Math.sin(T0*1.9)*.004*(1+2*H.fv)}}
  cam.fov*=1+.06*H.fv*(voHunt()?1:-1);dreadEl.style.opacity=clamp(H.fv*(.62+.38*hb),0,1);
  // the torch knows before you do
  const f=H.fv;if(f>.3&&!S.fl&&torch.intensity)torch.intensity*=1-.5*f*Math.max(0,Math.sin(T0*17)*Math.sin(T0*5.3)*Math.sin(T0*1.7)-.25);
  if(H.on)torch.intensity=Math.min(torch.intensity,Math.max(9,13*hyp(H.x-P.x,H.y-P.y)))}
 if(S.bob===0)sh*=.35;if(sh>.0005){cam.rotation.x+=(Math.random()-.5)*sh;cam.rotation.y+=(Math.random()-.5)*sh}
 R.toneMappingExposure*=k;loop('sc_dread',o?0:pl?clamp(.10+H.fv*.75,0,.8)*(H.n==='face'&&H.q>.5&&H.q<2.35?0:1):0,.5)}
const DEAD=['THE SHOW GOES ON','PRIYA','IT KNEW YOUR NAME','STAY WITH US, PRIYA','ONE MORE CLOWN'];
if(TEST)window.KILL=caught;window.HT={H,hauntPose,hauntOff,hauntStart,hauntSpot,calm,hNear};
