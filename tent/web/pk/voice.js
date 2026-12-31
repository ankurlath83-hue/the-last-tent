// ==================== THE VOICE THAT KNOWS YOUR NAME ====================
const VO={t:9,h:0,cool:0,said:0,many:0,tt:7,n:0};
const voHunters=()=>(MIR?[ref,boss]:ASY?[pup]:ARR?[clown,wid]:LAB?[crw]:PARK?[clown,whl,jes]:[clown,pup]).filter(b=>b&&b.o&&b.o.visible);
const voHunt=()=>MIR?(G.rk==='out'||G.rk==='loose'?ref:G.bk===4?boss:null):ASY?(G.ps===1||G.ps===2?pup:null):LAB?(G.k===2||G.k===5?crw:null):PARK?(G.wv>2.6&&whl.to(P.x,P.y)<14?whl:null):G.st===1?clown:null;
function voice(dt){VO.t-=dt;VO.cool-=dt;if(G.time<1.5){VO.many=0;VO.h=0;VO.t=Math.max(VO.t,11)}if(G.over||G.fin===2||MIR&&G.fin||ASY&&G.f)return;
 const safe=ASY&&inJ(P.x,P.y),q=voHunt();if(q&&!VO.h&&VO.cool<0){VO.cool=16;VO.t=rnd(7,12);play('pr_hunt'+(1+(VO.n++&1)),.95,rnd(.92,1.06),{x:q.x,y:q.y,z:1.7})}VO.h=!!q;
 const big=ASY?G.td&&inTh(P.x,P.y)&&P.y>8:MIR?G.bk===4&&(G.pt_||0)>1.6:ARR?G.fin===1:PARK||LAB?false:G.gen;if(big&&!VO.many){VO.many=1;VO.t=14;play('pr_many',MIR?.6:.8)}
 if(VO.t>0||q||safe)return;VO.t=rnd(15,29);const hs=voHunters().sort((a,b)=>a.to(P.x,P.y)-b.to(P.x,P.y)),b=hs[0],d=b?b.to(P.x,P.y):99,a=rnd(0,TAU),k=1+(VO.n++%3);
 if(P.hide&&d<14||d<3.6)play('pr_whis'+(1+(k&1)),.75,rnd(.94,1.04),{x:P.x-Math.cos(P.yaw+rnd(-.9,.9))*.9,y:P.y-Math.sin(P.yaw+rnd(-.9,.9))*.9,z:1.6});
 else if(ASY&&P.x>10&&P.y>7)play('pr_child',.8,rnd(.95,1.08),{x:15.6,y:11.6,z:2});
 else if(d<11)play('pr_near'+(1+(k&1)),.85,rnd(.92,1.05),{x:b.x,y:b.y,z:1.7});
 else{const r=b&&d<60?Math.min(1,13/d):0;play('pr_far'+k,1,rnd(.94,1.05),r?{x:P.x+(b.x-P.x)*r,y:P.y+(b.y-P.y)*r,z:2}:{x:P.x+Math.cos(a)*11,y:P.y+Math.sin(a)*11,z:2})}
 if(!VO.said&&!G.msg){VO.said=1;say('Something is calling your name. Priya.',4.5)}}
function voiceTitle(dt){VO.tt-=dt;if(VO.tt<0&&AC&&AC.state==='running'){VO.tt=rnd(16,26);play('pr_far'+(1+(VO.n++%3)),.45,rnd(.9,1),{x:cam.position.x+rnd(-6,6),y:-cam.position.z+rnd(-6,6),z:2})}}
