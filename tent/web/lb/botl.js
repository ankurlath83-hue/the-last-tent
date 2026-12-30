window.gameL=(D,sk)=>{S.diff=D;labT.clearLab();start();G.hands=1;const dt=1/30,I=I_(),c=B().crw,H=Math.hypot;let t=0,pt=null,rep=0,hid=0,deaths=0,resc=0;const log=[];let ord=[0,1,2];ord.sort(()=>Math.random()-.5);let last=[0,0],stuck=0;
 const fm=labT.fMap_();const run=()=>{while(!G.over&&t<900){t+=dt;let goal,use=false;const need=ord.find(i=>!G.jar[i]),have=G.jar.some(q=>q===1);const cr=H(c.x-P.x,c.y-P.y),danger=G.k>=4&&G.k<7;
   if(need!==undefined&&!(have&&sk.each)){goal=I.jars[need]}else if(have)goal=I.mach;else if(!G.call)goal=I.call;else if(!G.gen)goal=sk.wait;else goal=[0,17.3];
   const gd=H(goal[0]-P.x,goal[1]-P.y);
   if(!P.hide&&G.near&&/SAMPLE|LIFT|BOTTLE/.test(G.near[0])&&!(G.near[0]==='CALL THE LIFT'&&G.placed<3))use=true;
   // sense
   let creep=sk.careful&&(cr<sk.sense||(G.call&&cr<11)),still=false,rn=sk.run&&cr>13&&!labT.zone(P.x,P.y);
   if(danger&&cr<9){creep=true;if(G.bot&&G.k!==4&&!G.thrown){P.yaw=Math.atan2(P.y-c.y,P.x-c.x)+(Math.random()-.5)+Math.PI*(Math.random()<.5?1:0);inp.thr=true;G.thrown=1}}else if(G.k<3)G.thrown=0;
   if(G.call&&!G.gen&&gd<.8)still=true;if(danger&&cr<3&&sk.careful)still=G.k===6;
   if(G.gen){rn=cr>4;creep=!rn&&cr<6}
   rep-=dt;if(rep<0||!pt){pt=path(P.x,P.y,goal[0],goal[1],.36);rep=.4}while(pt.length>1&&H(pt[0][0]-P.x,pt[0][1]-P.y)<.3)pt.shift();let dx=pt[0][0]-P.x,dy=pt[0][1]-P.y,l=H(dx,dy)||1;dx/=l;dy/=l;
   if(danger&&cr<4.5&&!still){const ax=(P.x-c.x)/cr,ay=(P.y-c.y)/cr;dx=dx*.4+ax;dy=dy*.4+ay;l=H(dx,dy)||1;dx/=l;dy/=l}
   if(!use&&gd<.35)still=true;P.yaw+=((Math.atan2(dy,dx)-P.yaw+9.4248)%6.2832-3.1416)*Math.min(1,dt*7);const C=Math.cos(P.yaw),Sn=Math.sin(P.yaw),m=still?0:creep?.55:1;inp.my=m*(dx*C+dy*Sn);inp.mx=m*(dx*Sn-dy*C);inp.run=rn&&!creep&&!still;if(use)inp.use=true;
   const f=G.jar.join('')+(G.call?'c':'')+(G.gen?'g':'');tickAll(dt);const f2=G.jar.join('')+(G.call?'c':'')+(G.gen?'g':'');if(f!==f2)log.push(f2+'@'+(t|0));resc+=dt;if(resc>20){resc=0;if(H(P.x-last[0],P.y-last[1])<.3&&!still)stuck++;last=[P.x,P.y]}}};
 run();const first=G.win;inp.mx=inp.my=0;inp.run=false;return{win:G.win,who:G.who,t:t|0,log:log.join(' '),k:G.k,at:[P.x.toFixed(1),P.y.toFixed(1)],stuck}};
