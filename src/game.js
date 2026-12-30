import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import {clone as skClone} from 'three/examples/jsm/utils/SkeletonUtils.js';
const $=s=>document.querySelector(s),clamp=(x,a,b)=>x<a?a:x>b?b:x,lerp=(a,b,k)=>a+(b-a)*k,rnd=(a,b)=>a+Math.random()*(b-a),sm=x=>{x=clamp(x,0,1);return x*x*(3-2*x)},TAU=Math.PI*2,hyp=Math.hypot;
const angd=(a,b)=>{let d=(b-a)%TAU;if(d>Math.PI)d-=TAU;if(d<-Math.PI)d+=TAU;return d};
const Q=new URLSearchParams(location.search),TEST=Q.has('test'),TOUCH=matchMedia('(pointer:coarse)').matches||Q.has('touch');
// ---------- settings ----------
const S={diff:1,bri:4,vol:8,look:5,bob:1,gfx:0};try{Object.assign(S,JSON.parse(localStorage.getItem('tent')||'{}'))}catch(e){}
const keep=()=>{try{localStorage.setItem('tent',JSON.stringify(S))}catch(e){}};
const D3=(e,n,h)=>[e,n,h][S.diff];
// ---------- picture ----------
const cv=$('#c');let R;
try{R=new THREE.WebGLRenderer({canvas:cv,antialias:true,powerPreference:'high-performance'})}catch(e){$('#msgload').textContent='This browser cannot show 3D pictures.';throw e}
R.outputColorSpace=THREE.SRGBColorSpace;R.toneMapping=THREE.ACESFilmicToneMapping;R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFShadowMap;
const scene=new THREE.Scene();scene.background=new THREE.Color(0x030505);scene.fog=new THREE.FogExp2(0x050808,.042);
const cam=new THREE.PerspectiveCamera(56,1,.05,60);cam.rotation.order='YXZ';scene.add(cam);
const torch=new THREE.SpotLight(0xcfe4ff,0,26,.50,.75,1.7);torch.castShadow=true;torch.shadow.mapSize.set(1024,1024);torch.shadow.camera.near=.25;torch.shadow.camera.far=15;torch.shadow.bias=-.0012;torch.shadow.normalBias=.025;cam.add(torch);torch.position.set(.16,-.18,.06);cam.add(torch.target);torch.target.position.set(.1,-.05,-6);
const fill=new THREE.PointLight(0xbcd0e0,.16,5,1.6);cam.add(fill);
const spot=new THREE.SpotLight(0xbfe0ff,0,14,.42,.6,1.5);scene.add(spot,spot.target);
let pr=1,prMax=1.5,ACC=0,ACN=0,slow=0,fast=0;
function gfx(){const g=S.gfx||(TOUCH?2:3);prMax=[0,1,1.5,2][g];pr=Math.min(devicePixelRatio||1,prMax);torch.castShadow=g>1;torch.shadow.mapSize.set(g>2?1536:1024,g>2?1536:1024);if(torch.shadow.map){torch.shadow.map.dispose();torch.shadow.map=null}casters.forEach(m=>m.castShadow=g>2);size()}
function size(){const w=innerWidth,h=innerHeight;R.setPixelRatio(pr);R.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix()}
const casters=[];addEventListener('resize',size);addEventListener('orientationchange',()=>setTimeout(size,250));
// ---------- sound ----------
let AC=null,master=null;const buf={},raw={},loops={};
const SND='breath caught centiroar chase clatter click creak cstep drag drip drone gate genloop genstart heart laugh musicbox pick pupscream skitter slam spider squeak step sting twang'.split(' ');
function audioOn(){if(AC){if(AC.state!=='running')AC.resume();return}const C=window.AudioContext||window.webkitAudioContext;if(!C)return;AC=new C();master=AC.createGain();master.gain.value=S.vol/8;const cp=AC.createDynamicsCompressor();master.connect(cp);cp.connect(AC.destination);AC.resume();
 for(const n of SND)if(raw[n])AC.decodeAudioData(raw[n].slice(0)).then(b=>{buf[n]=b;if(loops[n]&&!loops[n].src)startLoop(n)}).catch(()=>{})}
function startLoop(n){const s=AC.createBufferSource(),g=AC.createGain(),b=buf[n];s.buffer=b;s.loop=true;s.loopStart=.05;s.loopEnd=b.duration-.06;g.gain.value=loops[n].v;s.connect(g);g.connect(master);s.start(0,.05);loops[n].src=s;loops[n].g=g}
function loop(n,v,t=.25){const l=loops[n]||(loops[n]={v:0});if(Math.abs(l.v-v)<.004)return;l.v=v;if(!AC)return;if(!l.src){if(buf[n]&&v>.002)startLoop(n);return}l.g.gain.setTargetAtTime(v,AC.currentTime,t)}
function play(n,v=1,p=1,at=null){if(!AC||!buf[n]||AC.state!=='running')return;const s=AC.createBufferSource(),g=AC.createGain();s.buffer=buf[n];s.playbackRate.value=p;g.gain.value=v;s.connect(g);
 if(at){const q=AC.createPanner();q.panningModel=TOUCH?'equalpower':'HRTF';q.distanceModel='inverse';q.refDistance=2.2;q.maxDistance=40;q.rolloffFactor=1.35;const z=at.z??1.4;if(q.positionX){q.positionX.value=at.x;q.positionY.value=z;q.positionZ.value=-at.y}else q.setPosition(at.x,z,-at.y);g.connect(q);q.connect(master)}else g.connect(master);s.start()}
function ear(){if(!AC)return;const l=AC.listener,p=cam.getWorldPosition(v3),f=cam.getWorldDirection(v4);if(l.positionX){l.positionX.value=p.x;l.positionY.value=p.y;l.positionZ.value=p.z;l.forwardX.value=f.x;l.forwardY.value=f.y;l.forwardZ.value=f.z;l.upY.value=1;l.upZ.value=0}else{l.setPosition(p.x,p.y,p.z);l.setOrientation(f.x,f.y,f.z,0,1,0)}}
const v3=new THREE.Vector3(),v4=new THREE.Vector3(),v5=new THREE.Vector3();
// ---------- walking map ----------
const GX=452,GY=346,X0=-22.6,Y0=-13.6,CELL=.1;let walk,sight,I;
const gateShut=()=>G.gate<.75;
function dist(x,y){const u=(x-X0)/CELL-.5,v=(y-Y0)/CELL-.5,i=Math.floor(u),j=Math.floor(v);if(i<0||j<0||i>GX-2||j>GY-2)return -1;const a=u-i,b=v-j,k=j*GX+i;return((walk[k]*(1-a)+walk[k+1]*a)*(1-b)+(walk[k+GX]*(1-a)+walk[k+GX+1]*a)*b-50)*.02}
function room(x,y){let d=dist(x,y);if(gateShut()&&Math.abs(x)<2)d=Math.min(d,Math.abs(y-13)-.08);return d}
function push(o,r){for(let n=0;n<4;n++){const d=room(o.x,o.y);if(d>=r)return;const e=.06,gx=room(o.x+e,o.y)-room(o.x-e,o.y),gy=room(o.x,o.y+e)-room(o.x,o.y-e),l=hyp(gx,gy)||1;o.x+=gx/l*(r-d+.002);o.y+=gy/l*(r-d+.002)}}
function sees(ax,ay,bx,by){const L=hyp(bx-ax,by-ay),n=Math.ceil(L/.08);for(let i=1;i<n;i++){const x=ax+(bx-ax)*i/n,y=ay+(by-ay)*i/n,c=Math.floor((x-X0)/CELL),d=Math.floor((y-Y0)/CELL);if(c<0||d<0||c>=GX||d>=GY)return false;const k=d*GX+c;if(sight[k>>3]&(128>>(k&7)))return false}return true}
const clear=(ax,ay,bx,by,r)=>{const L=hyp(bx-ax,by-ay),n=Math.ceil(L/.12)+1;for(let i=0;i<=n;i++)if(room(ax+(bx-ax)*i/n,ay+(by-ay)*i/n)<r)return false;return true};
// A* on a .3 m grid
const CX=150,CY=115,CS=.3,cost=new Float32Array(CX*CY),from=new Int32Array(CX*CY),stamp=new Int32Array(CX*CY),done=new Int32Array(CX*CY);let tick=0;
const cx=i=>X0+(i+.5)*CS,cy=j=>Y0+(j+.5)*CS;
function freeCell(x,y,r){let bi=-1,bd=1e9;const I0=clamp(Math.floor((x-X0)/CS),0,CX-1),J0=clamp(Math.floor((y-Y0)/CS),0,CY-1);for(let R_=0;R_<7&&bi<0;R_++)for(let j=J0-R_;j<=J0+R_;j++)for(let i=I0-R_;i<=I0+R_;i++){if(i<0||j<0||i>=CX||j>=CY||Math.max(Math.abs(i-I0),Math.abs(j-J0))!==R_)continue;if(room(cx(i),cy(j))<r)continue;const d=hyp(cx(i)-x,cy(j)-y);if(d<bd){bd=d;bi=j*CX+i}}return bi}
function path(ax,ay,bx,by,r=.36){if(clear(ax,ay,bx,by,r))return[[bx,by]];const s=freeCell(ax,ay,r),e=freeCell(bx,by,r);if(s<0||e<0)return[[bx,by]];tick++;const H=[],ei=e%CX,ej=e/CX|0,h=k=>hyp(k%CX-ei,(k/CX|0)-ej),pu=(k,f)=>{let i=H.length;H.push([f,k]);while(i){const p=i-1>>1;if(H[p][0]<=H[i][0])break;[H[p],H[i]]=[H[i],H[p]];i=p}},po=()=>{const t=H[0],l=H.pop();if(H.length){H[0]=l;let i=0;for(;;){let a=2*i+1,m=i;if(a<H.length&&H[a][0]<H[m][0])m=a;if(a+1<H.length&&H[a+1][0]<H[m][0])m=a+1;if(m===i)break;[H[m],H[i]]=[H[i],H[m]];i=m}}return t[1]};
 cost[s]=0;stamp[s]=tick;from[s]=-1;pu(s,h(s));let ok=false,best=s,bh=h(s);while(H.length){const k=po();if(done[k]===tick)continue;done[k]=tick;if(k===e){ok=true;break}const hh=h(k);if(hh<bh){bh=hh;best=k}const i=k%CX,j=k/CX|0;for(let dj=-1;dj<2;dj++)for(let di=-1;di<2;di++){if(!di&&!dj)continue;const a=i+di,b=j+dj;if(a<0||b<0||a>=CX||b>=CY)continue;const q=b*CX+a;if(done[q]===tick)continue;const d=room(cx(a),cy(b));if(d<r)continue;if(di&&dj&&(room(cx(a),cy(j))<r||room(cx(i),cy(b))<r))continue;const c=cost[k]+hyp(di,dj)*(1+clamp(.7-d,0,.4));if(stamp[q]!==tick||c<cost[q]){stamp[q]=tick;cost[q]=c;from[q]=k;pu(q,c+h(q))}}}
 let k=ok?e:best;const P=[];while(k>=0){P.push([cx(k%CX),cy(k/CX|0)]);k=from[k]}P.reverse();if(ok)P.push([bx,by]);const O=[];let c=[ax,ay],i=0;while(i<P.length){let m=i;for(let j=Math.min(P.length-1,i+40);j>i;j--)if(clear(c[0],c[1],P[j][0],P[j][1],r-.02)){m=j;break}O.push(P[m]);c=P[m];i=m+1}return O}
// ---------- things that walk ----------
class Beast{
 constructor(o,clips,scale,x,y,yaw=0){this.o=o;this.x=x;this.y=y;this.z=0;this.yaw=yaw;this.v=0;this.path=null;this.rep=0;o.scale.setScalar(scale);scene.add(o);this.mx=new THREE.AnimationMixer(o);this.a={};for(const c of clips)this.a[c.name]=this.mx.clipAction(c);this.cur='';this.amb={value:new THREE.Color()};this.turnRate=4.6;this.acc=9;o.traverse(m=>{if(m.isBone&&m.name==='Head')this.head=m;if(m.isMesh){m.frustumCulled=false;m.castShadow=true;m.receiveShadow=true}});this.place()}
 show(n,once=false,fade=.18){if(this.cur===n)return;const a=this.a[n],b=this.a[this.cur];this.cur=n;if(!a)return;a.reset();a.setLoop(once?THREE.LoopOnce:THREE.LoopRepeat,Infinity);a.clampWhenFinished=true;a.timeScale=1;a.play();if(b)a.crossFadeFrom(b,fade,false)}
 rate(r){const a=this.a[this.cur];if(a)a.timeScale=r}
 go(tx,ty,sp,dt){this.rep-=dt;if(this.rep<=0||!this.path){this.rep=.3+Math.random()*.1;this.path=path(this.x,this.y,tx,ty)}while(this.path.length>1&&hyp(this.path[0][0]-this.x,this.path[0][1]-this.y)<.3)this.path.shift();const p=this.path[0];const d=p?hyp(p[0]-this.x,p[1]-this.y):0;if(!p||(this.path.length===1&&d<.18)){this.stop(dt);return}const a=Math.atan2(p[1]-this.y,p[0]-this.x);this.v=lerp(this.v,sp,1-Math.exp(-dt*this.acc*.6));this.yaw+=clamp(angd(this.yaw,a),-this.turnRate*dt,this.turnRate*dt);const s=Math.min(d,this.v*dt);this.x+=Math.cos(a)*s;this.y+=Math.sin(a)*s;push(this,.33)}
 stop(dt){this.v=Math.max(0,this.v-dt*8)}
 face(x,y,k,dt){this.yaw+=angd(this.yaw,Math.atan2(y-this.y,x-this.x))*(1-Math.exp(-k*dt))}
 place(){this.o.position.set(this.x,this.z,-this.y);this.o.rotation.y=this.yaw}
 to(x,y){return hyp(x-this.x,y-this.y)}
}
// ---------- the game ----------
const G={mode:'load',gate:0},P={x:0,y:0,yaw:0,pitch:0};let clown,spd,pup,cen,segs=[],gateL,gateR,fuses=[],threadMat,worldMats=[],halos=[],endBalloon,fuseGlow;
const LAMP={warm:[1,.55,.25],green:[.28,1,.48],red:[1,.12,.07],purple:[.62,.24,1]};
const inp={mx:0,my:0,run:false,use:false,hold:false,torch:false,dx:0,dy:0},keys={};
const HIDE=()=>I.hides,SEGN=11,SEGL=.372;
function reset(){Object.assign(P,{x:I.start[0],y:I.start[1],yaw:-1.05,pitch:0,vx:0,vy:0,hide:null,back:null,step:0,stam:1,breath:1,torch:true});
 Object.assign(G,{over:0,win:0,who:0,fuses:0,gen:false,gate:0,t:18,time:0,msg:'',msgT:0,hint:false,amb:20,st:0,ch:0,rest:0,see:false,seeT:0,lost:0,goal:[I.clown[0],I.clown[1]],box:null,saw:false,cstep:0,voice:9,heart:0,stk:0,stkT:0,stkP:[0,0],ss:0,sT:9,wake:0,stir:0,shint:false,sRep:0,sStep:0,ssaw:false,ps:0,pT:0,pCool:0,alarm:0,pGoal:[0,0],pStep:0,phint:false,cs:0,cT:0,cStep:0,cRoar:0,tail:[0,0],flick:1,flickT:0,winS:0,near:null});
 const put=(b,x,y,a)=>{b.x=x;b.y=y;b.z=0;b.yaw=a;b.v=0;b.path=null;b.place()};put(clown,I.clown[0],I.clown[1],Math.PI);put(spd,I.spider[0],I.spider[1],0);put(pup,I.pup[0],I.pup[1],Math.PI);put(cen,-5.5,-11,0);clown.show('Idle',false,0);spd.show('Hang',false,0);pup.show('Idle',false,0);cen.show('Run',false,0);cen.o.visible=false;
 segs.forEach((s,i)=>{s.x=-5.5-.435-SEGL*(i+.5);s.y=-11+.4;s.o.visible=false});fuses.forEach(f=>{f.visible=true;f.userData.got=false});swing(0);endBalloon.visible=false;threadMat.uniforms.A.value=0;spot.intensity=0;gateLamp(false)}
const swing=k=>{gateL.rotation.y=Math.PI/2*1-0+0;gateL.rotation.y=gateL.userData.y0-k;gateR.rotation.y=gateR.userData.y0+k};
let gLamp;function gateLamp(on){if(gLamp)gLamp.material.color.setRGB(on?.1:1,on?1:.08,on?.3:.05)}
const say=(s,t=4)=>{G.msg=s;G.msgT=t},moving=()=>hyp(P.vx,P.vy),dirOf=h=>{const a=h[2]*Math.PI/180;return[Math.cos(a),Math.sin(a)]};
function setst(n){G.st=n;G.t=0;clown.rep=0}
function player(dt){
 const lk=(.3+S.look*.14);P.yaw-=inp.dx*lk;P.pitch=clamp(P.pitch-inp.dy*lk,-1.35,1.3);inp.dx=inp.dy=0;
 let fx=inp.mx+(keys.KeyD||keys.ArrowRight?1:0)-(keys.KeyA||keys.ArrowLeft?1:0),fy=inp.my+(keys.KeyW||keys.ArrowUp?1:0)-(keys.KeyS||keys.ArrowDown?1:0);const m=hyp(fx,fy);if(m>1){fx/=m;fy/=m}
 const wants=(inp.run||keys.ShiftLeft||keys.ShiftRight)&&m>.3&&!P.hide;if(P.stam<=.02)P.tired=true;if(P.stam>.18)P.tired=false;const run=wants&&!P.tired;
 P.stam=clamp(P.stam+dt*(run?(G.gen?D3(-.05,-.06,-.085):D3(-.11,-.14,-.17)):D3(.16,.13,.10)),0,1);const sp=run?4.65:2.35,c=Math.cos(P.yaw),s=Math.sin(P.yaw);
 if(!P.hide){const tx=(c*fy+s*fx)*sp,ty=(s*fy-c*fx)*sp,k=1-Math.exp(-dt*11);P.vx+=(tx-P.vx)*k;P.vy+=(ty-P.vy)*k;const ox=P.x,oy=P.y;P.x+=P.vx*dt;P.y+=P.vy*dt;push(P,.3);const v=hyp(P.x-ox,P.y-oy)/dt;if(v<moving()*.6){P.vx=(P.x-ox)/dt;P.vy=(P.y-oy)/dt}P.step+=moving()*dt;if(P.step>1.65){P.step=0;play('step',moving()>3?.75:.32,rnd(.88,1.12))}}else P.vx=P.vy=0;
 P.running=run&&moving()>3.2;
 if(inp.torch){inp.torch=false;P.torch=!P.torch;play('click')}
 const hold=P.hide&&(inp.hold||keys.Space)&&P.breath>.01;P.hold=hold;P.breath=clamp(P.breath+dt*(hold?D3(-.10,-.13,-.16):D3(.18,.15,.12)),0,1);loop('breath',hold?0:clamp((1-P.stam)*.8+(P.hide?.5:0),0,.8));
 // what is within reach
 let n=null;const fz=fuses.find(f=>!f.userData.got&&hyp(f.userData.x-P.x,f.userData.y-P.y)<1.8);
 if(P.hide)n=['GET OUT',getOut];else if(fz)n=['TAKE FUSE',()=>{fz.userData.got=true;fz.visible=false;G.fuses++;play('pick',.7);if(G.fuses>=4)say('You have all the fuses. Find the generator.',6)}];
 else if(!G.gen&&hyp(I.gen[0]-P.x,I.gen[1]-P.y)<2.2)n=['START IT',startGen];
 else if(!G.gen){const h=I.hides.find(h=>{const d=dirOf(h);return hyp(h[0]+d[0]*.6-P.x,h[1]+d[1]*.6-P.y)<1.25});if(h)n=['HIDE',()=>getIn(h)]}
 G.near=n;if(inp.use){inp.use=false;if(n)n[1]()}
 if(G.gen&&G.gate<1){G.gate=Math.min(1,G.gate+dt*.35);swing(sm(G.gate)*1.658)}
 if(P.y>15.6)won0()}
function getIn(h){const d=dirOf(h);G.box=h;G.saw=G.st===1&&G.lost<.7;G.ssaw=G.ss===2&&spd.to(P.x,P.y)<4.8;P.back=[h[0]+d[0]*.95,h[1]+d[1]*.95];P.hide=h;P.x=h[0]+d[0]*.02;P.y=h[1]+d[1]*.02;P.yaw=Math.atan2(d[1],d[0]);P.pitch=0;play('creak',.6)}
function getOut(){P.x=P.back[0];P.y=P.back[1];P.hide=null;push(P,.3);play('creak',.5)}
function startGen(){if(G.fuses<4){say('It needs 4 fuses. You have '+G.fuses+'.',3);play('click',.8,.6);return}
 G.gen=true;play('genstart',.8);say('The gate is opening. Something big woke up. RUN.',7);setst(0);G.see=false;G.seeT=0;G.cs=1;G.cT=0;fade(1,0,.9);clown.x=-19.5;clown.y=11.5;clown.path=null;clown.v=0;clown.place();loop('musicbox',0);loop('genloop',.2);play('gate',1,1,{x:0,y:13});gateLamp(true)}
function balloonClown(dt){G.t+=dt;const d=clown.to(P.x,P.y),st=G.st;G.dist=d;const los=!P.hide&&sees(clown.x,clown.y,P.x,P.y),a=Math.abs(angd(clown.yaw,Math.atan2(P.y-clown.y,P.x-clown.x)));
 G.see=los&&((d<(P.torch?D3(10.5,12,15.5):D3(6,7,9))&&a<1.32)||d<D3(1.9,2.4,2.8)||(st===1&&d<17));G.seeT=clamp(G.seeT+dt*(G.see?1:-.6),0,1);
 G.rest-=dt;if(G.rest>0){G.seeT=0;G.see=false}
 if(G.seeT>D3(.98,.9,.5)&&st!==1){G.ch=0;setst(1);G.lost=0;play('sting',.9);play('laugh',1,1,clown)}
 if(G.rest<=0&&moving()>3.2&&d<D3(7.5,9,12)&&(G.st===0||G.st===2)&&G.t>1){setst(2);G.goal=[P.x,P.y]}
 const there=hyp(G.goal[0]-clown.x,G.goal[1]-clown.y)<1.3;let front=null;if(G.box){const e=dirOf(G.box);front=[G.box[0]+e[0]*.95,G.box[1]+e[1]*.95]}
 let look=false;
 if(G.st===0){if(G.t>22||(there&&G.t>3.5)){const w=Math.random()<D3(.18,.26,.38)?[P.x,P.y]:[rnd(-21,21),rnd(-12.5,12.5)];const N=I.nodes.filter(n=>hyp(n[0],n[1])>8);N.sort((p,q)=>hyp(p[0]-w[0],p[1]-w[1])-hyp(q[0]-w[0],q[1]-w[1]));G.goal=N[0].slice();G.t=0}}
 else if(G.st===1){G.ch+=dt;if(G.ch>D3(5.5,7,10.5)&&d>2.2){setst(2);G.rest=D3(5.5,4.5,3);G.goal=[P.x,P.y];play('laugh',1,.85,clown);say('He has stopped to laugh. Hide!',2.5)}else if(G.see){G.lost=0;G.goal=[P.x,P.y]}else G.lost+=dt;if(P.hide&&G.saw){G.goal=front;if(clown.to(front[0],front[1])<1.4)return caught(1)}else if(G.lost>D3(1.4,1.7,2.3))setst(2);if(!P.hide&&d<1.35)return caught(1)}
 else if(G.st===2){if(G.t>14||there){if(P.hide&&d<9){setst(3);G.goal=front;G.lost=0}else if(G.t>6)setst(0)}}
 else if(G.st===3){G.goal=front;if(clown.to(front[0],front[1])<1.3){look=true;clown.face(G.box[0],G.box[1],6,dt);G.lost+=dt;if(G.lost>1.3&&G.lost<4.2&&P.hide&&!P.hold)return caught(1);if(G.lost>5){G.lost=0;setst(0);G.box=null}}else G.lost=0;if(G.st===3&&(!P.hide||G.t>25))setst(0)}
 const sp=G.st===1?D3(3.6,3.9,4.35):G.st===2?D3(2.3,2.6,2.8):D3(1.4,1.55,1.7);if(look||(G.st!==1&&there&&G.st!==3)||(G.st===2&&G.rest>D3(3,2.6,1.6)))clown.stop(dt);else clown.go(G.goal[0],G.goal[1],sp,dt);
 // wedged in the scenery?
 G.stkT+=dt;if(G.stkT>1){const mv=hyp(clown.x-G.stkP[0],clown.y-G.stkP[1]);G.stk=mv<.25&&!there&&G.st<3?G.stk+1:0;G.stkP=[clown.x,clown.y];G.stkT=0;if(G.stk>3){G.stk=0;if(d>7){const n=I.nodes.slice().sort((p,q)=>clown.to(p[0],p[1])-clown.to(q[0],q[1]))[0];clown.x=n[0];clown.y=n[1]}clown.path=null}}
 if(clown.v>.25){clown.show(G.st===1?'Run':'Walk');clown.rate(clown.v*(G.st===1?.167:.625))}else clown.show(G.st===3?'Peek':G.st===2?'Search':'Idle');
 G.cstep+=clown.v*dt;if(G.cstep>(G.st===1?1.9:1.18)){G.cstep=0;play('cstep',G.st===1?1:.6,rnd(.85,1.1),clown)}
 G.voice-=dt;if(G.voice<0){G.voice=rnd(7,17);Math.random()<.5?play('squeak',.7,1,clown):play('laugh',.55,.92,clown)}
 loop('musicbox',clamp(1-d*.055,0,1)*.38);G.heart-=dt;const nk=clamp(1-d*.09,0,1);if(G.heart<0&&nk>.1){G.heart=1.15-nk*.6;play('heart',nk*.9)}}
function skull(dt){G.sT+=dt;G.sRep-=dt;const h=I.spider,sd=spd.to(P.x,P.y),fl=hyp(h[0]-P.x,h[1]-P.y),inn=P.x<-12.85&&P.y<0,go=n=>{G.ss=n;G.sT=0;spd.rep=0};G.sd=sd;
 if(G.ss===0){spd.show('Hang');if(inn&&!G.shint){G.shint=true;say('Something is asleep on the ceiling. Walk softly, and do not stay.',6)}
  const w0=G.wake;if(inn&&fl<(P.running?5.2:3.3)&&!P.hide&&G.sT>3)G.wake+=dt*(P.running?3:moving()>.6?.8:.55);else G.wake=Math.max(0,G.wake-dt*.6);const top=D3(5,3.8,2.7);G.stir=clamp(G.wake/top,0,1);spd.rate(1+G.stir*2.2);if(w0<top*.45&&G.wake>=top*.45)play('creak',.8,1.25,spd);if(w0<top*.75&&G.wake>=top*.75)play('skitter',1,.8,spd);
  if(G.wake>=top){G.wake=0;go(1);spd.yaw=Math.atan2(P.y-spd.y,P.x-spd.x);spd.show('Drop',true,.05);play('spider',.95)}if(fl<11&&G.sRep<0){G.sRep=rnd(2.2,5);play('drip',.8,1,{x:h[0],y:h[1]})}}
 else if(G.ss===1){spd.face(P.x,P.y,5,dt);if(G.sT>D3(2,1.7,1.35))go(2)}
 else if(G.ss===2){spd.go(P.x,P.y,D3(2.85,3.15,3.45),dt);spd.show('Crawl');spd.rate(clamp(spd.v*.303,.25,1.4));G.sStep+=spd.v*dt;if(G.sStep>.95){G.sStep=0;play('skitter',.8,rnd(.85,1.15),spd)}if(!inn||(P.hide&&!G.ssaw))return go(3);if(sd<(P.hide?2.15:1.65)&&(!P.hide||G.ssaw))return caught(2)}
 else if(G.ss===3){spd.go(h[0],h[1],2.1,dt);spd.show('Crawl');spd.rate(clamp(spd.v*.303,.2,1.4));if(inn&&!P.hide&&sd<5.2&&G.sT>1)go(2);else if(spd.to(h[0],h[1])<.7){go(4);spd.show('Climb',true)}}
 else{spd.v=0;spd.x=lerp(spd.x,h[0],1-Math.exp(-4*dt));spd.y=lerp(spd.y,h[1],1-Math.exp(-4*dt));if(G.sT>1.28)go(0)}}
const segd=(x,y,s)=>{const dx=s[2]-s[0],dy=s[3]-s[1],t=clamp(((x-s[0])*dx+(y-s[1])*dy)/(dx*dx+dy*dy),0,1);return hyp(x-s[0]-dx*t,y-s[1]-dy*t)};
function puppeteer(dt){G.pT+=dt;G.pCool-=dt;const pd=pup.to(P.x,P.y),fl=hyp(P.x,P.y),go=n=>{G.ps=n;G.pT=0;pup.rep=0};G.pd=pd;if(fl<9&&!G.phint){G.phint=true;say('She is blind. Do not touch her threads, and do not run.',6)}
 let touch=false;if(fl<7&&G.pCool<0&&!P.hide)touch=I.threads.some(s=>segd(P.x,P.y,s)<.34);const loud=fl<7&&P.running&&G.pCool<0,bump=pd<1.2&&G.ps===0;
 if(touch||loud||bump){G.pCool=1.1;G.pGoal=[P.x,P.y];play('twang',.9);if(!G.gen&&(G.st===0||G.st===2)){setst(2);G.goal=[P.x,P.y]}if(G.ps===0||G.ps===4){go(1);pup.show('Alarm',true,.1);play('pupscream',1,1,pup)}else if(G.ps===3)go(2)}
 G.alarm=lerp(G.alarm,G.ps===1||G.ps===2?1:0,1-Math.exp(-5*dt));threadMat.uniforms.A.value=G.alarm;
 const mv=(x,y,s)=>{pup.go(x,y,s,dt);pup.show('Glide');G.pStep+=pup.v*dt;if(G.pStep>1.7){G.pStep=0;play('drag',.9,rnd(.85,1.1),pup)}};
 if(G.ps===0){pup.show('Idle');pup.stop(dt)}
 else if(G.ps===1){pup.face(G.pGoal[0],G.pGoal[1],7,dt);if(G.pT>1.25)go(2)}
 else if(G.ps===2){mv(G.pGoal[0],G.pGoal[1],D3(2.4,2.7,3));if(pd<2.3&&fl<7.6)G.pGoal=[P.x,P.y];if(pd<1.5&&!P.hide)return caught(3);if(pup.to(G.pGoal[0],G.pGoal[1])<.9||G.pT>9||hyp(pup.x,pup.y)>7.6)go(3)}
 else if(G.ps===3){pup.stop(dt);pup.show('Feel');if(pd<1.5&&moving()>.6)return caught(3);if(G.pT>2.9)go(4)}
 else{mv(I.pup[0],I.pup[1],1.5);if(pup.to(I.pup[0],I.pup[1])<.5)go(0)}}
function tail(){const c=Math.cos(cen.yaw),s=Math.sin(cen.yaw);let jx=cen.x-.435*c-.406*s,jy=cen.y-.435*s+.406*c;segs.forEach((g,i)=>{let dx=jx-g.x,dy=jy-g.y,l=hyp(dx,dy)||1;dx/=l;dy/=l;const h=i<SEGN?SEGL*.5:.02;g.x=jx-dx*h;g.y=jy-dy*h;g.o.position.set(g.x,0,-g.y);g.o.rotation.y=Math.atan2(dy,dx);jx-=dx*SEGL;jy-=dy*SEGL})}
function appear(v){cen.o.visible=v;segs.forEach(g=>g.o.visible=v)}
function centipede(dt){G.cT+=dt;const d=cen.to(P.x,P.y);G.cd=d;
 if(G.cs===1){if(G.cT>D3(3.4,2.8,1.7)){G.cs=2;G.cT=0;appear(true);cen.show('Roar',true,0);play('centiroar',1,1,cen);play('centiroar',.35);loop('chase',.55)}}
 else if(G.cs===2){if(G.cT>1.35)G.cs=3}
 else{cen.show('Run');const sp=lerp(D3(3.25,3.55,4.05),D3(4.8,5.4,6.4),clamp((d-4)/14,0,1));cen.go(P.x,P.y,sp,dt);cen.rate(clamp(cen.v*.26,.5,1.6));G.cStep+=cen.v*dt;if(G.cStep>1.75){G.cStep=0;play('clatter',1,rnd(.85,1.12),cen)}G.cRoar+=dt;if(G.cRoar>5.5){G.cRoar=0;play('centiroar',.8,rnd(.95,1.15),cen)}if(d<1.5)return caught(4)}
 tail()}
const KD={1:[.95,-.17],2:[1.22,-.05],3:[1.58,-.26],4:[1.40,-.30]};
function caught(w){if(G.over)return;G.who=w;G.over=.001;G.win=0;const k=[0,clown,spd,pup,cen][w];G.killer=k;k.show('Attack',true,.08);k.v=0;if(w===4)appear(true);play('caught',1);loop('breath',0);loop('musicbox',0);loop('chase',0);P.hide=null;G.near=null;if(navigator.vibrate)navigator.vibrate([60,40,220])}
function grab(dt){const k=G.killer,[d,z]=KD[G.who];let dx=k.x-P.x,dy=k.y-P.y,l=hyp(dx,dy)||1;dx/=l;dy/=l;const e=1-Math.exp(-7*dt);k.x+=(P.x+dx*d-k.x)*e;k.y+=(P.y+dy*d-k.y)*e;k.z+=(z-k.z)*e;k.yaw+=angd(k.yaw,Math.atan2(P.y-k.y,P.x-k.x))*e;if(k===cen)tail();
 k.place();k.o.updateMatrixWorld(true);k.head.getWorldPosition(v3);const ay=Math.atan2(-v3.z-P.y,v3.x-P.x),ap=Math.atan2(v3.y+.05-1.6,hyp(v3.x-P.x,-v3.z-P.y));const q=1-Math.exp(-11*dt);P.yaw+=angd(P.yaw,ay)*q;P.pitch+=(ap-P.pitch)*q}
function won0(){if(G.over)return;G.over=.001;G.win=1;G.winS=0;loop('chase',0,.6);loop('breath',0);loop('genloop',.05);appear(true);cen.show('Run');cen.rate(1.2);fade(1,0,.5);endBalloon.visible=true;G.near=null}
function won(dt){const o=G.over,k=clamp((o-.35)*.8,0,1);swing((1-Math.pow(k,2.4))*1.658);cen.x=.4;cen.y=7.6+clamp(o*.62,0,1)*3.75;cen.yaw=Math.PI/2;cen.place();tail();
 if(G.winS===0&&o>1.55){G.winS=1;play('slam',1);play('centiroar',.8);cen.show('Roar')}else if(G.winS===1&&o>3.4){G.winS=2;play('slam',.55,.8);loop('musicbox',.3)}else if(G.winS===2&&o>7.4){G.winS=3;play('laugh',.55,.9)}
 endBalloon.position.set(-.62+Math.sin(o*1.3)*.06,-.7+clamp(o-4.3,0,9)*.85,-15.7)}
function step(dt){if(G.over){G.over+=dt;if(G.win)won(dt);else if(G.over<2.2)grab(dt)}else{G.time+=dt;player(dt);if(!G.over){if(!G.gen)balloonClown(dt)}if(!G.over)skull(dt);if(!G.over)puppeteer(dt);if(!G.over&&G.cs)centipede(dt);
  G.amb-=dt;if(G.amb<0&&!G.gen){G.amb=rnd(15,34);const w={x:P.x+rnd(-15,15),y:P.y+rnd(-15,15)},r=Math.random();play(r<.42?'creak':r<.77?'squeak':'laugh',r<.42?.8:.45,rnd(.7,.95),w)}
  if(G.time>10&&!G.hint){G.hint=true;say(TOUCH?'Push the stick far, or tap RUN, to run. Hide in a wardrobe if he sees you.':'SHIFT to run. F for the torch. Hide in a wardrobe if he sees you.',7)}G.msgT-=dt}
 G.flickT-=dt;if(G.flickT<0){G.flickT=G.gen?rnd(.05,.5):rnd(.06,7);G.flick=Math.random()<(G.gen?.45:.3)?rnd(.35,.7):1}
 for(const b of[clown,spd,pup,cen]){if(!b.o.visible)continue;b.mx.update(dt);b.place()}if(cen.o.visible)segs.forEach(g=>g.mx&&g.mx.update(dt*(G.cs===3||G.win?1.2:.6)))}
// ---------- show a frame ----------
const ambAt=(b)=>{let r=.010,g=.014,l=.017;for(const[x,y,c]of I.lamps){const d=hyp(b.x-x,b.y-y),k=.30/(1+d*d*.35)*G.flick,q=LAMP[c];r+=q[0]*k;g+=q[1]*k;l+=q[2]*k}const d=hyp(b.x,b.y),k=.10*clamp(1.25-d*.15,0,1);b.amb.value.setRGB(r+k*.7,g+k,l+k*1.15)};
let T0=0;const blackEl=$('#black');let fd=null;function fade(a,b,t){fd={a,b,t,p:0}}
function draw(dt){T0+=dt;if(fd){fd.p+=dt;const k=clamp(fd.p/fd.t,0,1);blackEl.style.opacity=lerp(fd.a,fd.b,k*k*(3-2*k));if(k>=1)fd=null}
 threadMat.uniforms.T.value=T0;worldMats.forEach(m=>m.lightMapIntensity=LMI*lerp(1,G.flick,.55));halos.forEach(h=>{h.material.opacity=h.userData.o*G.flick});
 R.toneMappingExposure=.55*Math.pow(1.24,S.bri-4)*2.25;for(const b of[clown,spd,pup,cen])if(b.o.visible)ambAt(b);
 if(G.mode==='title'||(G.mode==='settings'&&G.from==='title')){cam.position.set(-6.9+Math.sin(T0*.21)*.10,1.35+Math.sin(T0*.33)*.04,-.75);const w=cam.aspect<1?0:1;cam.lookAt(.55,1.65,w?.25:2.4);cam.fov=cam.aspect<1?62:44;torch.intensity=0;fill.intensity=0;spot.position.set(-3.2,3.3,-1.2);spot.target.position.set(.55,1.2,2.6);spot.intensity=42;spot.color.set(0xbfe0ff)}
 else if(G.win){cam.position.set(.3+Math.sin(T0*1.7)*.02,1.45,-17.7);cam.lookAt(0,1.42,-13);cam.fov=48;torch.intensity=0;fill.intensity=0;spot.position.set(.9,2.3,-18);spot.target.position.set(0,1.25,-13);spot.intensity=95}
 else{spot.intensity=0;const bob=S.bob?Math.sin(P.step*1.904)*moving()*.0085:0;cam.position.set(P.x,1.6+bob,-P.y);cam.rotation.set(P.pitch,P.yaw-Math.PI/2,0);cam.fov=cam.aspect<1?74:56;const on=P.torch&&!P.hide,nr=Math.min(G.dist??99,(G.sd??99)*(G.ss?.55:9),(G.pd??99)*.75,G.cs>1?(G.cd??99)*.7:99);torch.intensity=G.over?5:on?clamp(nr*13,9,70):0;fill.intensity=G.over?.3:P.hide?1.7:.13}
 cam.near=G.mode==='play'&&P.hide&&!G.over?.6:.05;cam.updateProjectionMatrix();ear();R.render(scene,cam)}
let LMI=9;
// ---------- on screen ----------
const el={msg:$('#msg'),obj:$('#obj'),use:$('#use'),stam:$('#stam i'),stamb:$('#stam'),hold:$('#hold'),hb:$('#hold i'),peek:$('#peek')};let hudk='';
function hud(){const o=G.gen?'GET TO THE GATE':G.fuses>=4?'START THE GENERATOR':'FUSES '+G.fuses+' / 4',m=G.msgT>0&&!G.over?G.msg:'',u=G.near&&!G.over?G.near[0]:'',k=[o,m,u,P.hide?1:0,G.over?1:0,inp.run,P.torch,G.st===3&&P.hide].join('|');if(k!==hudk){hudk=k;el.obj.textContent=o;el.msg.textContent=m;el.msg.classList.toggle('on',!!m);el.use.textContent=TOUCH?u:u&&'E   '+u;el.use.classList.toggle('on',!!u);document.body.classList.toggle('hiding',!!P.hide);document.body.classList.toggle('over',!!G.over);$('#run').classList.toggle('lit',inp.run);$('#lamp').classList.toggle('lit',!!P.torch);el.peek.classList.toggle('on',G.st===3&&!!P.hide)}
 el.stam.style.transform=`scaleX(${P.stam.toFixed(3)})`;el.stamb.style.opacity=P.stam<.98?1:0;el.hb.style.transform=`scaleX(${P.breath.toFixed(3)})`}
const TIPS=['','He hunts by sight. Put out the torch, break away around a corner, then hide.','It sleeps on the workshop ceiling. Walk softly, take the fuse and go. It will not follow you far.','She is blind. Walk slowly through the gap, and touch nothing that glows.','Do not look back. Out of the door, turn right, run to the end, turn left, and out through the gate.'];
function screen(n){document.body.dataset.s=n;G.mode=n;document.querySelectorAll('.pg').forEach(p=>p.classList.toggle('on',p.id==='pg-'+n))}
function title(){reset();screen('title');fade(1,0,1.6);loop('musicbox',.5);loop('chase',0);loop('genloop',0);loop('breath',0);loop('drone',.5);ui()}
function start(){audioOn();reset();screen('play');fade(1,0,1.5);loop('drone',.55);loop('musicbox',0);loop('chase',0);loop('genloop',0);say('Find 4 fuses. Start the generator. Get out through the gate.',8);if(!TOUCH&&cv.requestPointerLock)try{const p=cv.requestPointerLock();p&&p.catch&&p.catch(()=>{})}catch(e){}}
function pause(){if(G.mode!=='play'||G.over)return;screen('pause');if(AC)AC.suspend();clearTouch();if(document.pointerLockElement)document.exitPointerLock()}
function resume(){screen('play');if(AC)AC.resume();if(!TOUCH&&cv.requestPointerLock)try{const p=cv.requestPointerLock();p&&p.catch&&p.catch(()=>{})}catch(e){}}
let endShown=false;function endings(){const t=G.win?9.2:1.8;if(G.over>t&&!endShown){endShown=true;if(G.win){const s=Math.floor(G.time);$('#wtime').textContent='Your time: '+(s/60|0)+' min '+s%60+' s, '+['Easy','Normal','Hard'][S.diff]}else $('#tip').textContent=TIPS[G.who];screen(G.win?'won':'dead');if(document.pointerLockElement)document.exitPointerLock()}
 const a=G.win?clamp((G.over-7.9)*1.1,0,1):clamp((G.over-1.25)*2.2,0,1);if(G.over&&!fd)blackEl.style.opacity=a;if(!G.over)endShown=false}
// menus
function ui(){$('#v-diff').textContent=['EASY','NORMAL','HARD'][S.diff];$('#d-diff').textContent=['The clowns are slower and notice you later. You can run for longer.','The way the show is meant to be.','Fast, sharp-eyed clowns. Very little breath to spare.'][S.diff];for(const[k,m]of[['bri',8],['vol',10],['look',10]])$('#b-'+k).style.width=S[k]/m*100+'%';$('#v-bob').textContent=S.bob?'ON':'OFF';$('#v-gfx').textContent=['AUTO','LOW','MEDIUM','HIGH'][S.gfx];if(master)master.gain.value=S.vol/8}
const act={play:start,diff(){S.diff=(S.diff+1)%3},settings(){G.from=G.mode;screen('settings')},back(){screen(G.from||'title')},bob(){S.bob^=1},gfx(){S.gfx=(S.gfx+1)%4;gfx()},resume,again:start,menu(){if(AC)AC.resume();title()}};
for(const k of['bri','vol','look']){const m=k==='bri'?8:10;act[k+'-']=()=>S[k]=clamp(S[k]-1,0,m);act[k+'+']=()=>S[k]=clamp(S[k]+1,0,m)}
document.addEventListener('click',e=>{const b=e.target.closest('[data-a]');if(!b)return;audioOn();act[b.dataset.a]();play('click',.6,1.1);ui();keep()});
// ---------- fingers ----------
const stick=$('#stick'),nub=$('#stick i');let mv=null,lk=null;function clearTouch(){mv=lk=null;inp.mx=inp.my=0;inp.hold=false;inp.run=false;stick.classList.remove('on')}
const pad=$('#pad');pad.addEventListener('pointerdown',e=>{if(e.pointerType==='mouse')return;e.preventDefault();audioOn();if(e.clientX<innerWidth*.45&&!mv){mv={id:e.pointerId,x:e.clientX,y:e.clientY};stick.style.left=e.clientX+'px';stick.style.top=e.clientY+'px';stick.classList.add('on');nub.style.transform=''}else if(!lk)lk={id:e.pointerId,x:e.clientX,y:e.clientY};try{pad.setPointerCapture(e.pointerId)}catch(_){}});
pad.addEventListener('pointermove',e=>{if(mv&&e.pointerId===mv.id){const r=52;let x=e.clientX-mv.x,y=e.clientY-mv.y,l=hyp(x,y);if(l>r*1.9)inp.auto=true;else if(l<r*1.4)inp.auto=false;if(l>r){x*=r/l;y*=r/l}nub.style.transform=`translate(${x}px,${y}px)`;const k=l<7?0:1;inp.mx=x/r*k;inp.my=-y/r*k;if(inp.auto&&!inp.run)inp.run=inp.byStick=true;if(!inp.auto&&inp.byStick)inp.run=inp.byStick=false}else if(lk&&e.pointerId===lk.id){const s=.0052*Math.min(1.15,900/Math.max(innerWidth,500));inp.dx+=(e.clientX-lk.x)*s;inp.dy+=(e.clientY-lk.y)*s;lk.x=e.clientX;lk.y=e.clientY}});
const up=e=>{if(mv&&e.pointerId===mv.id){mv=null;inp.mx=inp.my=0;inp.auto=false;if(inp.byStick)inp.run=inp.byStick=false;stick.classList.remove('on')}if(lk&&e.pointerId===lk.id)lk=null};pad.addEventListener('pointerup',up);pad.addEventListener('pointercancel',up);
const btn=(s,d,u)=>{const b=$(s);b.addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();b.classList.add('dn');d()});for(const n of['pointerup','pointercancel','pointerleave'])b.addEventListener(n,()=>{b.classList.remove('dn');u&&u()})};
btn('#use',()=>inp.use=true);btn('#run',()=>{inp.run=!inp.run;inp.byStick=false});btn('#lamp',()=>inp.torch=true);btn('#hold',()=>inp.hold=true,()=>inp.hold=false);btn('#pz',pause);
for(const n of['gesturestart','contextmenu','dblclick'])document.addEventListener(n,e=>e.preventDefault());document.addEventListener('touchmove',e=>{if(!e.target.closest('.pg'))e.preventDefault()},{passive:false});
// keyboard and mouse, for a computer
addEventListener('keydown',e=>{if(e.repeat)return;keys[e.code]=1;if(G.mode==='play'){if(e.code==='KeyE')inp.use=true;if(e.code==='KeyF')inp.torch=true;if(e.code==='KeyP'||e.code==='Escape')pause();if(e.code==='Space')e.preventDefault()}else if(e.code==='Enter'){if(G.mode==='title'||G.mode==='dead'||G.mode==='won')start();else if(G.mode==='pause')resume()}});addEventListener('keyup',e=>keys[e.code]=0);
document.addEventListener('mousemove',e=>{if(document.pointerLockElement===cv&&G.mode==='play'){inp.dx+=e.movementX*.0021;inp.dy+=e.movementY*.0021}});cv.addEventListener('click',()=>{if(G.mode==='play'&&!TOUCH&&!document.pointerLockElement)try{cv.requestPointerLock()}catch(e){}});document.addEventListener('pointerlockchange',()=>{if(!TOUCH&&!document.pointerLockElement&&G.mode==='play'&&!G.over&&!TEST)pause()});
document.addEventListener('visibilitychange',()=>{if(document.hidden){if(G.mode==='play'&&!G.over)pause();else if(AC)AC.suspend()}else if(AC&&G.mode!=='pause')AC.resume()});
cv.addEventListener('webglcontextlost',e=>{e.preventDefault();$('#lost').classList.add('on')});
// ---------- loading ----------
const base=document.baseURI;let got=0,all=0;
async function grabFile(u,as){const r=await fetch('a/'+u);if(!r.ok)throw new Error(u+' ('+r.status+')');const d=await(as==='json'?r.json():r.arrayBuffer());got++;$('#bar i').style.width=got/all*100+'%';return d}
const gl=new GLTFLoader();gl.setMeshoptDecoder(MeshoptDecoder);const model=async n=>{const b=await grabFile(n+'.glb');return new Promise((a,z)=>gl.parse(b,'',a,z))};
const tl=new THREE.TextureLoader();const tex=(n,srgb,rep=true)=>new Promise((a,z)=>tl.load('a/t/'+n+'.webp',t=>{if(srgb)t.colorSpace=THREE.SRGBColorSpace;if(rep)t.wrapS=t.wrapT=THREE.RepeatWrapping;t.flipY=false;t.anisotropy=4;got++;$('#bar i').style.width=got/all*100+'%';a(t)},undefined,()=>z(new Error(n))));
function skin(m,b,o={}){m.roughness=1;m.metalness=0;if(m.map)m.map.anisotropy=4;m.onBeforeCompile=s=>{s.uniforms.uAmb=b.amb;s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform vec3 uAmb;').replace('#include <map_fragment>',`#include <map_fragment>\n{float l=dot(diffuseColor.rgb,vec3(.3,.6,.1));diffuseColor.rgb=mix(vec3(l),diffuseColor.rgb,1.12)*${(o.gain||.6).toFixed(2)};}`).replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=clamp(roughnessFactor*.66,.12,1.);').replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>\n{vec3 b_=diffuseColor.rgb/${(o.gain||.6).toFixed(2)};totalEmissiveRadiance+=diffuseColor.rgb*uAmb*(.55+.45*normalize(vNormal).y);${o.red?'float k=clamp((b_.r-b_.g*3.2-b_.b*1.2-.16)*7.,0.,1.);totalEmissiveRadiance+=b_*k*vec3(1.3,.08,.06)*.8;':''}}`)};m.needsUpdate=true}
function glowTex(){const c=document.createElement('canvas');c.width=c.height=128;const x=c.getContext('2d'),g=x.createRadialGradient(64,64,0,64,64,64);g.addColorStop(0,'rgba(255,255,255,1)');g.addColorStop(.12,'rgba(255,255,255,.55)');g.addColorStop(.4,'rgba(255,255,255,.13)');g.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=g;x.fillRect(0,0,128,128);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return t}
async function load(){const T=['board','dust','metal','mud','plank','stripe','wood'],PO=['poster1','poster2','poster3'];all=9+T.length*3+3+1+SND.length+3;
 const J=await grabFile('level.json','json');I=J;[walk,sight]=(await Promise.all([grabFile('walk.bin'),grabFile('sight.bin')])).map(b=>new Uint8Array(b));
 const sn=Promise.all(SND.map(async n=>{try{raw[n]=await grabFile('s/'+n+'.mp3')}catch(e){got++;console.warn('sound',n)}}));
 const maps={};const tx=Promise.all([...T.flatMap(n=>[['_c',1],['_n',0],['_r',0]].map(async([k,s])=>maps[n+k]=await tex(n+k,s))),...PO.map(async n=>maps[n+'_c']=await tex(n+'_c',1)),(async()=>{const t=await new Promise((a,z)=>tl.load('a/light.webp',a,undefined,()=>z(new Error('light'))));t.colorSpace=THREE.SRGBColorSpace;t.flipY=false;t.channel=1;t.generateMipmaps=false;t.minFilter=THREE.LinearFilter;got++;maps.light=t})()]);
 const[world,props,bc,sp,pu,ce,sg,ta]=await Promise.all(['world','props','balloon','spider','puppet','centipede','seg','tail'].map(model));await tx;
 const gt=glowTex(),halo=(x,y,z,c,s,o)=>{const m=new THREE.Sprite(new THREE.SpriteMaterial({map:gt,color:new THREE.Color(...c),blending:THREE.AdditiveBlending,depthWrite:false,transparent:true,opacity:o,fog:false}));m.position.set(x,z,-y);m.scale.setScalar(s);m.userData.o=o;scene.add(m);return m};
 // the circus
 const W=world.scene;scene.add(W);const list=[];W.traverse(m=>{if(m.isMesh)list.push(m)});
 for(const m of list){const n=m.material.name.replace('W_','');m.receiveShadow=true;m.matrixAutoUpdate=false;let q;
  if(n==='thread'){threadMat=q=new THREE.ShaderMaterial({uniforms:{T:{value:0},A:{value:0}},vertexShader:'varying float d;varying float f;uniform float A;void main(){vec4 w=modelMatrix*vec4(position,1.);vec4 v=viewMatrix*w;f=-v.z;w.xyz+=normalize(mat3(modelMatrix)*normal)*(.0012*f+.001);d=w.x*2.1-w.z*1.7;gl_Position=projectionMatrix*viewMatrix*w;}',fragmentShader:'varying float d;varying float f;uniform float T,A;void main(){float p=pow(.5+.5*sin(d*2.2-T*mix(2.2,16.,A)),6.);vec3 c=mix(vec3(.10,.78,.64),vec3(1.,.10,.06),A)*(.62+.9*p);c+=vec3(.5)*p*p;gl_FragColor=vec4(c*exp(-f*.05),1.);}'});m.receiveShadow=false}
  else if(n==='glow')q=new THREE.MeshBasicMaterial({vertexColors:true,color:0xffffff,fog:false});
  else{const po=n.startsWith('poster');q=new THREE.MeshStandardMaterial({color:0xffffff,roughness:n==='paint'?.52:1,metalness:0,lightMap:maps.light,lightMapIntensity:LMI,vertexColors:n==='paint'});if(n!=='paint'){q.map=maps[n+'_c'];if(!po){q.normalMap=maps[n+'_n'];q.roughnessMap=maps[n+'_r'];q.normalScale.set(1,1)}else q.roughness=.8}if(n==='stripe')q.side=THREE.DoubleSide;worldMats.push(q);if(!['stripe','mud','dust','board'].includes(n))casters.push(m)}
  m.material=q}
 for(const[x,y,c]of I.lamps){halos.push(halo(x,y,3.12,LAMP[c],2.6,.55),halo(x,y,3.13,[1,1,1],.42,.8));const g=new THREE.ConeGeometry(1.9,3.0,20,1,true),q=new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,side:THREE.DoubleSide,uniforms:{c:{value:new THREE.Color(...LAMP[c])},opacity:{value:1}},vertexShader:'varying float h;varying vec3 n,v;void main(){h=uv.y;vec4 p=modelViewMatrix*vec4(position,1.);n=normalize(normalMatrix*normal);v=normalize(-p.xyz);gl_Position=projectionMatrix*p;}',fragmentShader:'varying float h;varying vec3 n,v;uniform vec3 c;void main(){float e=pow(abs(dot(n,v)),1.6);gl_FragColor=vec4(c*e*h*h*.085,1.);}'}),m=new THREE.Mesh(g,q);m.position.set(x,1.65,-y);scene.add(m)}
 {const g=new THREE.ConeGeometry(4.6,8,28,1,true),q=new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,side:THREE.DoubleSide,vertexShader:'varying float h;varying vec3 n,v;void main(){h=uv.y;vec4 p=modelViewMatrix*vec4(position,1.);n=normalize(normalMatrix*normal);v=normalize(-p.xyz);gl_Position=projectionMatrix*p;}',fragmentShader:'varying float h;varying vec3 n,v;void main(){float e=pow(abs(dot(n,v)),2.);gl_FragColor=vec4(vec3(.42,.62,.78)*e*(.15+.85*h)*.10,1.);}'}),m=new THREE.Mesh(g,q);m.position.set(0,4,0);scene.add(m)}
 gLamp=halo(2.4,12.85,2.5,[1,.08,.05],1.5,.8);halo(2.4,12.85,2.5,[1,.5,.4],.25,.8);
 // things you use
 const pm={S_metal:new THREE.MeshStandardMaterial({color:0x3a3a38,roughness:.5,metalness:.3}),S_gen:new THREE.MeshStandardMaterial({color:0x2c4a40,roughness:.55}),S_brass:new THREE.MeshStandardMaterial({color:0xa87a35,roughness:.4,metalness:.4}),S_glowa:new THREE.MeshBasicMaterial({color:0xffb050}),S_cream:new THREE.MeshStandardMaterial({color:0xb9a98a,roughness:.7}),S_balloon:new THREE.MeshPhysicalMaterial({color:0x9c1512,roughness:.16,transparent:true,opacity:.93,emissive:0x6a0a08})};
 const pr_={};for(const c of[...props.scene.children]){c.traverse(m=>{if(m.isMesh){m.material=pm[m.material.name]||pm.S_metal;m.castShadow=true}});pr_[c.name.replace(/[._]?\d+$/,'')]=c}
 const wrap=o=>{const g=new THREE.Group();g.add(o);scene.add(g);return g};gateL=wrap(pr_.gateleaf);gateR=wrap(skClone(pr_.gateleaf));gateL.position.set(-1.45,0,-13);gateR.position.set(1.45,0,-13);gateL.userData.y0=-Math.PI/2;gateR.userData.y0=Math.PI/2;
 I.fuses.forEach(([x,y,z],i)=>{const g=wrap(skClone(pr_.fuse));g.scale.setScalar(1.5);g.position.set(x,z,-y);g.rotation.y=i*.7;g.userData={x,y,got:false};const h=halo(0,0,.12,[1,.6,.2],.75,.75);g.add(h);fuses.push(g)});
 endBalloon=wrap(pr_.balloon);endBalloon.scale.setScalar(.8);
 // the clowns
 const mk=(g,s,at,o)=>{const b=new Beast(g.scene,g.animations,s,at[0],at[1]);g.scene.traverse(m=>{if(!m.isMesh)return;const n=m.material.name;if(n==='S_balloon'||n==='S_worm')m.material=new THREE.MeshPhysicalMaterial({color:0xa81a1a,roughness:.15,transparent:true,opacity:.88,emissive:0x340404});else if(n==='S_cream')m.material=pm.S_cream;else skin(m.material,b,o)});return b};
 clown=mk(bc,2.3,I.clown,{gain:.85});spd=mk(sp,2.3,I.spider,{gain:.62,red:1});pup=mk(pu,2.45,I.pup,{gain:.66,red:1});cen=mk(ce,2.35,[-5.5,-11],{gain:.80,red:1});let cm;cen.o.traverse(m=>{if(m.isMesh)cm=m.material});
 for(let i=0;i<=SEGN;i++){const o=i<SEGN?skClone(sg.scene):ta.scene;o.scale.setScalar(2.35);o.traverse(m=>{if(m.isMesh){m.material=cm;m.frustumCulled=false;m.castShadow=true}});scene.add(o);const g={o,x:0,y:0};if(i<SEGN){g.mx=new THREE.AnimationMixer(o);const a=g.mx.clipAction(sg.animations[0]);a.play();a.time=(i*.37%1)*a.getClip().duration}segs.push(g)}
 await sn;gfx();reset();screen('title');ui();fade(1,0,1.8);
 cen.o.visible=true;segs.forEach(s=>s.o.visible=true);R.compile(scene,cam);cen.o.visible=false;segs.forEach(s=>s.o.visible=false)}
let last=0,frames=0,fpsT=0,fps=0;
function frame(t){requestAnimationFrame(frame);if(G.mode==='load')return;const dt=Math.min(.05,(t-last)/1000||.016),real=(t-last)/1000;last=t;frames++;fpsT+=real;if(fpsT>=1){fps=frames/fpsT;frames=0;fpsT=0;
  if(G.mode==='play'&&!TEST){if(fps<50)slow++;else slow=0;if(fps>58)fast++;else fast=0;if(slow>=2&&pr>.7){pr=Math.max(.7,pr*.85);slow=0;fast=-6;size()}else if(fast>=10&&pr<Math.min(devicePixelRatio,prMax)){pr=Math.min(Math.min(devicePixelRatio,prMax),pr*1.1);fast=0;size()}}}
 if(TEST&&G.hands)return;tickAll(dt);draw(dt)}
function tickAll(dt){if(G.mode==='play'||G.mode==='dead'||G.mode==='won'){step(dt);endings();hud()}else if(G.mode==='title'||G.mode==='settings'){pup.mx.update(dt);G.flick=1}}
load().then(()=>{$('#load').classList.add('gone');requestAnimationFrame(frame)}).catch(e=>{console.error(e);$('#msgload').textContent='Could not load '+(e.message||e)+'. Check your connection and open the page again.'});
if(TEST)Object.assign(window,{G,P,S,I_:()=>I,inp,keys,start,tickAll,draw,B:()=>({clown,spd,pup,cen,segs}),path,room,sees,R,caught,THREE,cam,fpsNow:()=>fps,setLMI:v=>LMI=v,scene,setst,torch});
if('serviceWorker'in navigator&&location.protocol==='https:'&&!TEST)navigator.serviceWorker.register('sw.js').catch(()=>{});
