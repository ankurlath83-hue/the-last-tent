window.gameP=(D,skill)=>{S.diff=D;start();G.hands=1;const dt=1/30,I=I_(),B_=B();let order=[3,0,2,1].filter(()=>1);if(skill.mix)order.sort(()=>Math.random()-.5);let look=0,lk=null,t=0,stuck=0,lx=0,ly=0,bub=skill.bub;const log=[];let pt=null,rep=0,wait=0;
 while(!G.over&&t<900){t+=dt;let goal=null,use=null;const left=order.find(i=>!G.on[i]);
  if(bub&&G.bubN>0&&!G.bub&&!G.bubT){goal=[-18.2,-16.2];use=hyp_(P.x+18.2,P.y+16.2)<.7}else if(G.bubT)goal=[P.x,P.y];
  else if(left!==undefined){const b=I.brk[left];goal=[b[3],b[4]];use=hyp_(b[3]-P.x,b[4]-P.y)<.6}else goal=[0,23.2];
  rep-=dt;if(rep<0||!pt){pt=path(P.x,P.y,goal[0],goal[1],.36);rep=.4}while(pt.length>1&&hyp_(pt[0][0]-P.x,pt[0][1]-P.y)<.3)pt.shift();
  let dx=pt[0][0]-P.x,dy=pt[0][1]-P.y,l=hyp_(dx,dy)||1;dx/=l;dy/=l;let mv=l<.12?0:1;
  // the rail
  const w=B_.whl,r=hyp_(P.x,P.y),nr=hyp_(P.x+dx*1.1,P.y+dy*1.1);if(G.ws<3&&((r>9.7&&nr<9.75)||(r<7.15&&nr>7.1))&&G.ws!==0){const a=Math.atan2(P.y,P.x);let s=((a-G.wa)*G.wd)%(2*Math.PI);if(s<0)s+=2*Math.PI;const tm=s*8.4/Math.max(G.wv,D_(D));if(tm<skill.gap||s>2*Math.PI-.35){mv=0}}
  let run=G.gen||(P.stam>.5&&skill.run);if(P.stam<.1)run=false;
  // eyes
  look-=dt;const near=B_.men.filter(m=>m.act&&hyp_(m.x-P.x,m.y-P.y)<skill.care).sort((a,b)=>hyp_(a.x-P.x,a.y-P.y)-hyp_(b.x-P.x,b.y-P.y));
  if(look<0){look=rnd_(skill.g0,skill.g1);lk=lk?null:near.length?near[0]:null;if(lk)look=skill.glance}
  const ty=lk?Math.atan2(lk.y-P.y,lk.x-P.x):Math.atan2(dy,dx);let da=(ty-P.yaw)%(2*Math.PI);if(da>Math.PI)da-=2*Math.PI;if(da<-Math.PI)da+=2*Math.PI;P.yaw+=Math.max(-skill.turn*dt,Math.min(skill.turn*dt,da));P.pitch=0;
  const c=Math.cos(P.yaw),s=Math.sin(P.yaw);inp.my=mv*(dx*c+dy*s);inp.mx=mv*(dx*s-dy*c);inp.run=run;if(use)inp.use=true;const f=G.fuses;tickAll(dt);if(G.fuses!==f)log.push(G.fuses+'@'+(t|0));}
 inp.mx=inp.my=0;inp.run=false;return{win:G.win,who:G.who,t:t|0,n:G.fuses,log:log.join(' '),at:[P.x.toFixed(1),P.y.toFixed(1)]}};const hyp_=Math.hypot,rnd_=(a,b)=>a+Math.random()*(b-a),D_=d=>[4.2,5.1,6.2][d];
