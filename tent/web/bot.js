window.bot=(name)=>{const {clown,spd,pup,cen}=B(),L=I_(),dt=1/40;S.diff=window.DD??1;start();G.hands=true;const park=(b,x,y)=>{b.x=x;b.y=y;b.path=null};let near=99,t=0,log=[];
 const aim=(x,y)=>P.yaw=Math.atan2(y-P.y,x-P.x);const walk=(x,y,run,stopd=.35)=>{const d=Math.hypot(x-P.x,y-P.y);aim(x,y);inp.my=d>stopd?1:0;inp.run=!!run;return d<=stopd};
 const run=(pts,o={})=>{let i=0;while(t<(o.T||60)&&!G.over){if(i<pts.length){const p=pts[i];if(walk(p[0],p[1],p[2])){if(p[3])inp.use=true;i++}}else{inp.my=0;if(!o.wait)break}tickAll(dt);t+=dt;o.each&&o.each()}inp.my=0;inp.run=false};
 const nav=(x,y,r,use)=>{let p=path(P.x,P.y,x,y,.4);return p.map((q,i)=>[q[0],q[1],r,use&&i===p.length-1])};
 const end=x=>({test:name,res:G.over?(G.win?'WON':'caught by '+G.who):'safe',t:+t.toFixed(1),fuses:G.fuses,hid:!!P.hide,st:G.st,ss:G.ss,ps:G.ps,cs:G.cs,near:+near.toFixed(1),...x});
 if(name==='chase'){park(clown,17,10.5);clown.yaw=-1.57;P.x=17;P.y=4;P.yaw=1.57;run([],{T:20,wait:1});return end()}
 if(name==='flee'){park(clown,-11,9);clown.yaw=-1.57;P.x=-11;P.y=3;let q=nav(-8.6,-11.2,1);run(q,{T:30});const h=L.hides[2];run([[h[0],h[1]+.9,0,1]],{T:32});const h0=!!P.hide;while(t<70&&!G.over&&!(G.st===0&&t>20)){inp.hold=G.st===3&&G.lost>1;tickAll(dt);t+=dt}return end({h0})}
 if(name==='hidenobreath'){park(clown,15,8);const h=L.hides[5];P.x=h[0]-.95;P.y=h[1];inp.use=true;tickAll(dt);setst(2);G.goal=[h[0]-2.5,h[1]];while(t<30&&!G.over){tickAll(dt);t+=dt}return end()}
 if(name==='hidebreath'){park(clown,15,8);const h=L.hides[5];P.x=h[0]-.95;P.y=h[1];inp.use=true;tickAll(dt);setst(2);G.goal=[h[0]-2.5,h[1]];let pk=0;while(t<40&&!G.over){inp.hold=G.st===3&&G.lost>.8;if(G.st===3)pk=1;tickAll(dt);t+=dt;if(pk&&G.st===0)break}inp.use=true;tickAll(dt);return end({pk})}
 park(clown,18,10);
 if(name==='spider'){P.x=-14;P.y=-7.4;run([[-16.2,-8.6]],{T:9,wait:1});return end()}
 if(name==='spiderrun'){P.x=-14;P.y=-7.4;run([[-15.6,-8.4]],{T:4});run([[-13.6,-7.5,1],[-11,-7.6,1],[-10.8,-2,1]],{T:20,wait:1});return end()}
 if(name==='pupsneak'){P.x=-7.9;P.y=.7;run([[-4.4,.75],[-2.75,.3],[-2.55,-1.05,0,1],[-2.75,.3],[-4.4,.75],[-11,.3]],{T:40,each(){near=Math.min(near,G.pd)}});return end()}
 if(name==='puptouch'){P.x=-7.9;P.y=.7;run([[-4.4,.75],[-2.75,.3],[-1.2,-.1],[-.9,-.9],[-.7,-1.4]],{T:14,wait:1});return end()}
 if(name==='pupescape'){P.x=-7.9;P.y=.7;run([[-4.6,-2]],{T:8});run([[-5.8,.2,1],[-8.6,.3,1],[-11,.3,1],[-11,-6,1]],{T:22,wait:1});return end()}
 if(name==='full'){ // the whole game: every fuse on foot, then the chase
  const F=L.fuses.map(f=>[f[0],f[1]]);const go=(x,y,r,u,T)=>{let g=0;while(!G.over&&Math.hypot(x-P.x,y-P.y)>1.2&&g++<6)run(nav(x,y,r,0),{T:t+T});if(u&&!G.over){aim(x,y);inp.use=true;tickAll(dt)}};
  if(window.PARK)G.vis=0;const keepoff=()=>{park(clown,-19,11.5);G.st=0;G.seeT=0};
  const seq=[()=>go(...F[0],0,1,60),()=>go(...F[1],0,1,90)];
  const each=(n,f)=>{f();log.push(n+':'+G.fuses+'@'+t.toFixed(0)+(G.over?' over'+G.who:''))};
  const o=tickAll;each('dress',()=>{go(-20.6,4.25,0,1,60)});each('work',()=>{go(-13.6,-7.5,0,0,60);run([[-18.4,-10.6,0,1],[-13.6,-7.6,0],[-11,-7.5,0]],{T:t+20})});each('ring',()=>{go(-11,.4,0,0,40);run([[-7.9,.7],[-4.4,.75],[-2.75,.3],[-2.55,-1.05,0,1],[-2.75,.3],[-4.4,.75],[-7.9,.7],[-11,.3]],{T:t+40})});each('cage',()=>go(...F[3===9?0:1],0,1,120));each('gen',()=>go(18.4,-9,0,0,90));inp.use=true;tickAll(dt);const t1=t;let q=[[14.5,-7.5,1],[11.2,-7.4,1],[11,9.6,1],[9.6,11,1],[.2,11,1],[0,13,1],[0,16.5,1]];run(q,{T:t+60,each(){if(G.cs===3)near=Math.min(near,G.cd)}});return end({log,chase:+(t-t1).toFixed(1),stam:+P.stam.toFixed(2)})}
 if(name.startsWith('final')){P.x=18.2;P.y=-9;G.fuses=4;inp.use=true;tickAll(dt);tickAll(dt);const r=name!=='finalwalk';let q=[[14.5,-7.5,r],[11.2,-7.4,r],[11,9.6,r],[9.6,11,r],[.2,11,r],[0,13,r],[0,16.5,r]];if(name==='finalstop')q=q.slice(0,2);if(name==='finalidle')q=[];run(q,{T:60,wait:1,each(){if(G.cs===3)near=Math.min(near,G.cd)}});return end({gen:G.gen,stam:+P.stam.toFixed(2)})}
};
