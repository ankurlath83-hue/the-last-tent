window.gameA=(D,sk)=>{S.diff=D;arrT.clearArr();start();G.hands=1;const dt=1/30,I=I_(),H=Math.hypot;let t=0,pt=null,rep=0,log=[],last='',hold=0,stuckT=0,lx=0,ly=0,st=0;inp.use=true;tickAll(dt);
 while(!G.over&&t<900){t+=dt;if(G.mode==='note'){document.querySelector('[data-a=noteok]').click()}if(G.mode==='lock'){while(!G.open)[1,9,0,8].forEach((v,i)=>{for(let k=0;k<v&&!G.open;k++)arrT.turnDial(i,1)});G.mode='play';screen_('play')}
  const c=B().clown,w=B().wid;let goal,use=false;
  if(!G.open)goal=[0,-17.5];else if(!G.key)goal=[-19.0,2.0];else if(!G.fuel)goal=[-9.4,12.9];else if(!G.shed)goal=[12.2,2];else if(!G.pow)goal=[I.gen[0],I.gen[1]];else goal=[0,33];
  if(G.near&&(/LOCK|KEY|FUEL|DOOR|CORD|BATT/.test(G.near[0])||(sk.read&&/READ|TAPE|LOOK/.test(G.near[0]))))use=true;if(G.near&&/ENGINE/.test(G.near[0]))use=false;
  const cd=H(c.x-P.x,c.y-P.y),ch=G.bm&&G.st===1,sus=G.bm&&!ch&&cd<sk.sense;
  if(sk.hide&&G.bm&&(ch&&cd>5||G.st===2&&cd<9)&&!P.hide&&!G.hs){const h=I.hides.slice().sort((a,b)=>H(a[0]-P.x,a[1]-P.y)-H(b[0]-P.x,b[1]-P.y))[0];if(H(h[0]-P.x,h[1]-P.y)<13&&!ch){goal=[h[0]+Math.cos(h[2]*Math.PI/180)*.95,h[1]+Math.sin(h[2]*Math.PI/180)*.95];if(G.near&&G.near[0]==='HIDE')use=true}}
  if(P.hide){hold+=dt;inp.hold=G.st===3&&cd<4;if(hold>5&&G.st!==3&&G.st!==1&&cd>6){use=true;hold=0;G.hs=1;setTimeout(()=>0)}}else hold=0;if(cd>12)G.hs=0;
  rep-=dt;if(rep<0||!pt){pt=path(P.x,P.y,goal[0],goal[1],.34);rep=.4}while(pt.length>1&&H(pt[0][0]-P.x,pt[0][1]-P.y)<.3)pt.shift();let dx=pt[0][0]-P.x,dy=pt[0][1]-P.y,l=H(dx,dy)||1;dx/=l;dy/=l;
  let run=ch||(sk.run&&!G.bm&&!B().sents.some(s=>!s.dead&&H(s.x-P.x,s.y-P.y)<7));let still=H(goal[0]-P.x,goal[1]-P.y)<.3&&!ch;
  for(const s of B().sents){const d=H(s.x-P.x,s.y-P.y);if(!s.dead&&d<2.1){const ax=(P.x-s.x)/d,ay=(P.y-s.y)/d;dx+=ax*.9;dy+=ay*.9;const m=H(dx,dy)||1;dx/=m;dy/=m}}
  if(ch&&cd<6){const ax=(P.x-c.x)/cd,ay=(P.y-c.y)/cd;dx=dx*.5+ax*1.2;dy=dy*.5+ay*1.2;const m=H(dx,dy)||1;dx/=m;dy/=m}
  P.torch=!(sus&&sk.dark)&&!(sk.dark&&B().sents.some(s=>!s.dead&&H(s.x-P.x,s.y-P.y)<7));P.cr=!!(sus&&sk.dark&&!ch);
  let ya=Math.atan2(dy,dx),pi=0;const wd=H(w.x-P.x,w.y-P.y);if(G.wk===1&&P.x>13&&G.shed&&P.x<24&&wd<sk.look&&G.wc<=0){st+=dt;if(st>sk.react){ya=Math.atan2(w.y-P.y,w.x-P.x);pi=Math.min(1.25,Math.atan2(G.wz-.9-P.eye,Math.max(.05,wd)));P.torch=true}}else st=0;
  P.yaw+=((ya-P.yaw+9.4248)%6.2832-3.1416)*Math.min(1,dt*7);P.pitch+=(pi-P.pitch)*Math.min(1,dt*6);const C=Math.cos(P.yaw),S_=Math.sin(P.yaw),m=still?0:1;inp.my=m*(dx*C+dy*S_);inp.mx=m*(dx*S_-dy*C);inp.run=run;if(use)inp.use=true;tickAll(dt);
  const f=[G.cp,G.key?'k':'',G.fuel?'f':'',G.shed?'d':'',G.pow?'P':'',G.fin||''].join('');if(f!==last){log.push(f+'@'+(t|0));last=f}stuckT+=dt;if(stuckT>25){if(H(P.x-lx,P.y-ly)<.3&&!P.hide&&!G.fin)log.push('STILL '+P.x.toFixed(1)+','+P.y.toFixed(1)+' '+(G.near&&G.near[0]));lx=P.x;ly=P.y;stuckT=0}}
 inp.mx=inp.my=0;inp.run=false;return{win:G.win,who:G.who,t:t|0,log:log.slice(0,14).join(' '),at:[P.x.toFixed(1),P.y.toFixed(1)]}};
