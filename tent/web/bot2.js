// a careful but ordinary player: walks to goals, runs from the clown, hides when out of sight
window.game=(D,react=.5)=>{const {clown,spd,pup,cen}=B(),L=I_(),dt=1/40;S.diff=D;start();G.hands=true;let ev=null,ci=0,t=0,rep=0,pth=[],flee=null,seen=0,chases=0,was=0;const F=L.fuses;
 const spots=[[[-20.0,4.25]],[[19.2,9.0]],[[-13.6,-7.5],[-18.4,-10.6]],[[-7.9,.7],[-4.4,.75],[-2.75,.3],[-2.55,-1.05]]],exits=[[],[],[[-13.6,-7.6]],[[-2.75,.3],[-4.4,.75],[-7.9,.7]]];let todo=[0,2,3,1],legs=null,phase=0;
 const go=(x,y,run)=>{rep-=dt;if(rep<=0||!pth.length){pth=path(P.x,P.y,x,y,.4);rep=.4}while(pth.length>1&&Math.hypot(pth[0][0]-P.x,pth[0][1]-P.y)<.35)pth.shift();const p=pth[0];P.yaw=Math.atan2(p[1]-P.y,p[0]-P.x);inp.my=Math.hypot(x-P.x,y-P.y)>.3?1:0;inp.run=run;return Math.hypot(x-P.x,y-P.y)<.4};
 while(!G.over&&t<600){t+=dt;if(G.st===1&&!was){chases++;ev=[t.toFixed(1),clown.to(P.x,P.y).toFixed(1),[P.x|0,P.y|0]+'']}was=G.st===1;const c=clown.to(P.x,P.y);
  if(!G.gen){const inring=Math.hypot(P.x,P.y)<6.8&&phase;seen=G.st===1?seen+dt:0;
   if(P.hide){inp.my=0;inp.hold=G.st===3&&G.lost>.9;if((G.st===0&&c>5)||t>P.hidT+30){inp.use=true;legs=null;flee=null}tickAll(dt);continue}
   if(G.st===1&&seen>react&&!inring){ // run to the far patrol point he is not in front of; hide if he has lost sight
    const h=L.hides.map(h=>({h,d:Math.hypot(h[0]-P.x,h[1]-P.y)})).sort((a,b)=>a.d-b.d)[0];
    if(!flee||Math.hypot(flee[0]-P.x,flee[1]-P.y)<1){let bs=-1e9;for(const n of L.nodes){if(Math.hypot(n[0],n[1])<8)continue;const pt=path(P.x,P.y,n[0],n[1],.4);let l=0,x=P.x,y=P.y,m=99;for(const q of pt){l+=Math.hypot(q[0]-x,q[1]-y);x=q[0];y=q[1];m=Math.min(m,clown.to(x,y)-l*.15)}const sc=Math.min(l,22)+m*2.2-(m<2?40:0);if(sc>bs&&l>3){bs=sc;flee=n}}pth=[]}
    go(flee[0],flee[1],true);if(G.lost>.75&&h.d<1.9){inp.use=true;P.hidT=t}tickAll(dt);legs=null;continue}
   flee=null;if(G.st===2&&c<9&&!inring){const h=L.hides.map(h=>({h,d:Math.hypot(h[0]-P.x,h[1]-P.y)})).sort((a,b)=>a.d-b.d)[0];if(h.d<7&&!(G.see)){const a=h.h[2]*Math.PI/180;if(go(h.h[0]+Math.cos(a)*.95,h.h[1]+Math.sin(a)*.95,true)){inp.use=true;P.hidT=t}tickAll(dt);legs=null;continue}}
   if(!legs){const T=todo.filter(i=>!0);if(!T.length)legs=[[18.4,-9,0,1]];else{legs=spots[T[0]].map((p,i,a)=>[p[0],p[1],0,i===a.length-1?1:0]);legs.push(...exits[T[0]].map(p=>[p[0],p[1],0,0]))}pth=[];phase=0}
   const g=legs[0];if(g){if(go(g[0],g[1],!!g[2]||(G.ps>0&&todo[0]===3&&phase))){if(g[3]){const b=G.fuses;inp.use=true;tickAll(dt);t+=dt;if(G.fuses>b)todo.shift()}legs.shift();pth=[];phase=todo.length!==4||legs.length<3?1:1;if(!legs.length){legs=null;phase=0}}}}
  else{const q=[[14.5,-7.5],[11.2,-7.4],[11,9.6],[9.6,11],[.2,11],[0,13],[0,16.5]];go(q[Math.min(ci,6)][0],q[Math.min(ci,6)][1],true)&&ci++}
  tickAll(dt)}
 return{D,res:G.over?(G.win?'WON':'by'+G.who):'time',t:Math.round(t),fuses:G.fuses,chases,ev,stam:+P.stam.toFixed(2),flee,at:[P.x|0,P.y|0]+'',hs:G.box?1:0,st:G.st}};
