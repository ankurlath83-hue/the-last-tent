// ==================== POLISH: menus, first steps, phone manners ====================
const MTN={1:4,2:9,3:7,4:10,5:0,6:8,7:5,8:18,9:21},DONE=()=>S.done||(S.done={});
function chCards(){const L=[[3,'CHAPTER 1','THE LAST PERFORMANCE'],[4,'CHAPTER 1, PART TWO','THE HALL OF MIRRORS'],[5,'CHAPTER 2','THE ASYLUM'],[0,'OLD SHOW','MOONLIGHT PARK'],[1,'OLD SHOW','THE ROTTEN CIRCUS'],[2,'OLD SHOW','THE LABORATORY']],has=k=>{try{return!!localStorage.getItem(k)}catch(e){return false}},sv={2:'tent_lab',3:'c27',4:'c28',5:'c29'};
 $('#cgrid').innerHTML=L.map(([n,a,b])=>{const t=DONE()[n],e=n===4?(S.ends||[]).length:n===5?(S.endy||[]).length:0;return`<button class="cc${n===S.ch?' now':''}" data-a="go${n}" style="background-image:linear-gradient(transparent 30%,rgba(5,2,2,.92) 88%),url(a/c/ch${n}.webp)"><small>${a}</small><b>${b}</b><em>${sv[n]&&has(sv[n])?'SAVED GAME':t?'FINISHED '+(t/60|0)+':'+String(t%60).padStart(2,'0'):''}${e?(t||has(sv[n])?', ':'')+'ENDINGS '+e+' / 3':''}</em></button>`}).join('')}
function wonNote(){const s=Math.floor(G.time),d=DONE();if(!d[S.ch]||s<d[S.ch])d[S.ch]=s;keep()}
function deadCard(){const n=MTN[G.who],p=String(n).padStart(2,'0'),im=$('#dcard');im.style.backgroundImage=n?`url(a/c/${p}.webp)`:'none';$('#dwho').textContent=G.who===5?'A MANNEQUIN CAUGHT YOU':n&&MON[n-1]?MON[n-1][1].toUpperCase()+' CAUGHT YOU':''}
// tap twice before a saved game is thrown away
let armT=0;const over0=act.over;act.over=()=>{if(performance.now()<armT){armT=0;return over0()}armT=performance.now()+3000;setTimeout(ui,3050)};
// the whole screen, sideways, and awake
let wl=null;async function wake(){try{if(navigator.wakeLock&&!wl){wl=await navigator.wakeLock.request('screen');wl.addEventListener('release',()=>wl=null)}}catch(e){}}
function big(){if(!TOUCH||TEST)return;wake();const d=document.documentElement;if(document.fullscreenElement||matchMedia('(display-mode:fullscreen)').matches||matchMedia('(display-mode:standalone)').matches||!d.requestFullscreen)return;d.requestFullscreen({navigationUI:'hide'}).then(()=>window.screen.orientation.lock('landscape')).catch(()=>{})}
document.addEventListener('click',e=>{const b=e.target.closest('[data-a]');if(b&&['play','over','resume','again'].includes(b.dataset.a))big()});
document.addEventListener('visibilitychange',()=>{if(!document.hidden&&G.mode==='play')wake()});
if(document.documentElement.requestFullscreen){$('#turn span').textContent='Turn your phone sideways, or tap here';$('#turn').addEventListener('click',big)}
// thumbs: shown once, gone as soon as both have been used
const TU={m:0,l:0,x:0,y:0,a:0,on:false};function thumbs(dt){if(!TOUCH||S.tut||G.over||G.mode!=='play'||P.hide||document.body.classList.contains('cine')||G.time<.6){if(TU.on){TU.on=false;$('#tut').classList.remove('on')}TU.x=P.x;TU.y=P.y;TU.a=P.yaw;return}
 if(!TU.on){TU.on=true;$('#tut').classList.add('on')}TU.m+=hyp(P.x-TU.x,P.y-TU.y);TU.l+=Math.abs(P.yaw-TU.a);TU.x=P.x;TU.y=P.y;TU.a=P.yaw;$('#tu-m').classList.toggle('ok',TU.m>2);$('#tu-l').classList.toggle('ok',TU.l>1.2);if(TU.m>2&&TU.l>1.2){S.tut=1;keep();TU.on=false;$('#tut').classList.remove('on')}}
// film grain from one small picture instead of a filter the phone has to work out again and again
{const c=document.createElement('canvas');c.width=c.height=192;const x=c.getContext('2d'),d=x.createImageData(192,192);for(let i=0;i<d.data.length;i+=4){const v=Math.random()*255|0;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=255}x.putImageData(d,0,0);$('#grain').style.backgroundImage=`url(${c.toDataURL('image/png')})`}
