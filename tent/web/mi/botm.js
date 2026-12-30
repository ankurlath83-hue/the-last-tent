window.gameM=(D,sk)=>{S.diff=D;mirT.clearMir();start();G.hands=1;const dt=1/30,I=I_(),H=Math.hypot,CC=[1.5,31];let t=0,pt=null,rep=0,log=[],last='',lx=0,ly=0,stuckT=0,re=0,dk=0,fl=null,hold=0,want=[3,1,1],covers=0,outs=0,pr='',duckOk=[1,1],tour=[];for(let i=0;i<(sk.tour||0);i++)tour.push(I.nodes[Math.random()*I.nodes.length|0]);
 while(!G.over&&t<900){t+=dt;if(G.mode==='note')document.querySelector('[data-a=noteok]').click();const B_=B(),f=B_.ref,b=B_.boss,St=B_.stds;if(tour.length&&G.rk!=='loose'&&!P.hide&&P.y<12){if(H(tour[0][0]-P.x,tour[0][1]-P.y)<.7)tour.shift()}let goal,use=false,run=false,stop=false,cr=false;
  if(G.rk!==pr){if(G.rk==='out')outs++;pr=G.rk}
  if(tour.length&&!G.md)goal=tour[0];else if(!G.proj)goal=[I.proj[0]+.95,I.proj[1]+.3];else if(!G.md){let i=St.findIndex((s,i)=>s.k!==want[i]);if(i<0){goal=[1.5,9]}else{goal=[St[i].x+(i==2?-.1:.1),St[i].y-1.0];if(G.near&&/TURN/.test(G.near[0])&&H(St[i].x-P.x,St[i].y-P.y)<1.45&&!St.some(s=>s.b>0))use=true}}
  else if(P.y<19.7&&!G.bk)goal=[1.5,20.4];else if(G.fin){goal=sk.end===2?[I.sit[0],I.sit[1]-.85]:[I.door[0],I.door[1]-1];if(G.near&&/LEAVE|SIT/.test(G.near[0]))use=true}
  else if(G.bk===4){goal=[1.5,46];run=true}else{let bi=-1,bd=99;for(let i=0;i<3;i++)if(G.bp[i]<4){const p=mirT.brPos(i),d=H(p[0]-P.x,p[1]-P.y);if(d<bd){bd=d;bi=i}}const p=mirT.brPos(bi),a=Math.atan2(p[1]-CC[1],p[0]-CC[0]);goal=[CC[0]+Math.cos(a)*5.9,CC[1]+Math.sin(a)*5.9];if(G.near&&/BRAKE/.test(G.near[0])&&G.bk===1&&G.pT<=0)use=true}
  if(G.near&&/LAMP|BATT/.test(G.near[0]))use=true;
  // the glass
  const m=G.rm,fd=H(f.x-P.x,f.y-P.y);if(!G.md||P.y<12){if(sk.cover&&m&&(G.rk==='in'&&G.rme>sk.cover||G.rk==='out')){const d=H(m.x-P.x,m.y-P.y);if(d<(G.rk==='out'?2.6:6)){goal=[m.x+m.nx*.95+m.ny*.5,m.y+m.ny*.95+m.nx*.5];run=G.rk==='out'}}
   if(sk.cover&&G.near&&/COVER/.test(G.near[0])&&(G.rk==='in'||G.rk==='out')&&H(m.x+m.nx*.7-P.x,m.y+m.ny*.7-P.y)<1.4){use=true;covers++}
   if(G.rk==='loose'&&!P.hide){run=true;if(!fl||H(fl[0]-P.x,fl[1]-P.y)<1){const N=I.nodes.filter(n=>H(n[0]-P.x,n[1]-P.y)>4);N.sort((p,q)=>{const sc=n=>{const pa=path(P.x,P.y,n[0],n[1],.34),q0=pa[0];const u=H(q0[0]-P.x,q0[1]-P.y)||1,v=((q0[0]-P.x)*(f.x-P.x)+(q0[1]-P.y)*(f.y-P.y))/u/(fd||1);return H(n[0]-f.x,n[1]-f.y)-v*9};return sc(q)-sc(p)});fl=N[0];pt=null}goal=fl;
     if(sk.hide&&fd>5&&!sees(f.x,f.y,P.x,P.y)){const h=I.hides.slice().sort((a,b)=>H(a[0]-P.x,a[1]-P.y)-H(b[0]-P.x,b[1]-P.y))[0];if(H(h[0]-P.x,h[1]-P.y)<6){goal=[h[0]+Math.cos(h[2]*Math.PI/180)*.95,h[1]+Math.sin(h[2]*Math.PI/180)*.95];if(G.near&&G.near[0]==='HIDE')use=true}}}else fl=null}
  if(P.hide){use=G.rk!=='loose'&&G.rk!=='home';}
  // the carousel
  if(G.bk===2){re+=dt;if(re>sk.react+(G.eo?0:0))stop=true;if(G.sT<1.2)stop=false}else re=0;
  const r=H(P.x-CC[0],P.y-CC[1]);if(G.bk>0&&G.bk<4&&r<7.2){const az=Math.atan2(P.y-CC[1],P.x-CC[0]);[-.71,.71].forEach((s,k)=>{let e=((az-b.yaw-s+9.4248)%6.2832+6.2832)%6.2832-3.1416;if(e>1.2||e<-1.2)duckOk[k]=Math.random()<sk.duck;if(duckOk[k]&&e<.62*Math.max(1,G.wv/1.2)&&e>-.2)cr=true});if(cr)use=false}
  if(G.bk>0&&G.bk<4){const w=H(P.x-goal[0],P.y-goal[1])<.35;if(w)stop=true}
  rep-=dt;if(rep<0||!pt){pt=path(P.x,P.y,goal[0],goal[1],.34);rep=.35}while(pt.length>1&&H(pt[0][0]-P.x,pt[0][1]-P.y)<.3)pt.shift();let dx=pt[0][0]-P.x,dy=pt[0][1]-P.y,l=H(dx,dy)||1;dx/=l;dy/=l;
  if(G.bk===4){const d=H(b.x-P.x,b.y-P.y);if(d<8){let ax=(P.x-b.x)/d,ay=(P.y-b.y)/d;dx+=ax*.9*(8-d)/3;dy+=ay*.9*(8-d)/3;const q=H(dx,dy);dx/=q;dy/=q}}
  if(G.bk>0&&G.bk<4&&r<4.9){dx+=(P.x-CC[0])/r*.8;dy+=(P.y-CC[1])/r*.8;const q=H(dx,dy);dx/=q;dy/=q}
  P.cr=cr;P.yaw+=((Math.atan2(dy,dx)-P.yaw+9.4248)%6.2832-3.1416)*Math.min(1,dt*7);const C=Math.cos(P.yaw),S_=Math.sin(P.yaw),k=stop||(H(goal[0]-P.x,goal[1]-P.y)<.2)?0:1;inp.my=k*(dx*C+dy*S_);inp.mx=k*(dx*S_-dy*C);inp.run=run;if(use)inp.use=true;tickAll(dt);
  const g=[G.proj?'L':'',St.map(s=>s.k).join(''),G.md?'D':'',G.bk||'',G.bn||'',G.fin||''].join('');if(g!==last){log.push(g+'@'+(t|0));last=g}stuckT+=dt;if(stuckT>25){if(H(P.x-lx,P.y-ly)<.3&&!P.hide)log.push('STILL '+P.x.toFixed(1)+','+P.y.toFixed(1)+' '+(G.near&&G.near[0]));lx=P.x;ly=P.y;stuckT=0}}
 inp.mx=inp.my=0;inp.run=false;return{win:G.win,end:G.end,who:G.who,t:t|0,cp:G.cp,bk:G.bk,bn:G.bn,covers,outs,log:log.slice(-9).join(' '),at:[P.x.toFixed(1),P.y.toFixed(1)]}};
