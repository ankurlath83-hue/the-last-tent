import re
s=open('game.js').read()
def r(a,b,n=1):
    global s;assert a in s,a;s=s.replace(a,b) if n==0 else s.replace(a,b,n)
r("async function grabFile(u,as){const r=await fetch('a/'+u);","const av=u=>window.AV&&AV[u]?u+'?h='+AV[u]:u;THREE.DefaultLoadingManager.setURLModifier(av);\nasync function grabFile(u,as){let r;for(let i=0;;i++)try{r=await fetch(av('a/'+u));if(r.ok||i>1)break}catch(e){if(i>1)throw new Error(u)}finally{if(i<2&&!(r&&r.ok))await new Promise(q=>setTimeout(q,700*(i+1)))}")
r("if(G.win){const s=Math.floor(G.time);","if(G.win){wonNote();const s=Math.floor(G.time);")
r("else $('#tip').textContent=TIPS[G.who];","else{$('#tip').textContent=TIPS[G.who];deadCard()}")
r("G.killer=k;","G.killer=k;if(MTN[w])new Image().src='a/c/'+String(MTN[w]).padStart(2,'0')+'.webp';")
r("chapters(){page('chapters')}","chapters(){chCards();page('chapters')}")
r("page('chapters')},go3()","act.chapters()},go3()")
r("$('#so').textContent=AR2?'NEW GAME':'START OVER';","$('#so').textContent=performance.now()<armT?'THIS DELETES YOUR SAVE. TAP AGAIN':AR2?'NEW GAME':'START OVER';")
r("screen('pause');","$('#pz-o').textContent=el.obj.textContent;screen('pause');")
r("hud()}else if(G.mode==='title'","hud();thumbs(dt)}else if(G.mode==='title'")
# archive: only the creatures that are in the show, and how many you have met
a=s.index("function archive(){");b=s.index("$('#card').classList.remove('on')}",a)
s=s[:a]+"""function archive(){const L=[1,2,3,4,5,7,8,9,10,18,21];$('#acount').textContent='MET '+L.filter(n=>S.seen.includes(n)).length+' OF '+L.length;$('#grid').innerHTML=L.concat(6).map(n=>{const p=String(n).padStart(2,'0'),k=n!==6&&S.seen.includes(n);return`<button class="cd${k?' on':''}" data-a="card${n}" ${k?'':'disabled'}><i style="background-image:url(a/c/${p}s.webp)"></i><b>${n===6?'COMING LATER':k?MON[n-1][1]:'NOT MET'}</b></button>`}).join('');"""+s[b:]
r("load().then(()=>{$('#load').classList.add('gone');","load().then(()=>{if(hauntBody()){H.o.visible=true;R.compile(scene,cam);H.o.visible=false}$('#load').classList.add('gone');")
r("e.message||e)+'. Check your connection and open the page again.'","e.message||e)+'. Check your connection.';$('#retry').style.display='flex';$('#ltip').textContent=''")
r("navigator.serviceWorker.register('sw.js').catch(()=>{});","{navigator.serviceWorker.register('sw.js').catch(()=>{});navigator.serviceWorker.ready.then(q=>setTimeout(()=>{const c=navigator.connection;if(!(c&&c.saveData))q.active.postMessage('rest')},20000)).catch(()=>{})}")
r("\nload().then(","\n"+open('pk/polish.js').read()+"\n{const L=TIPS.filter(t=>t);const q=()=>$('#ltip').textContent=L[Math.random()*L.length|0];q();const t=setInterval(()=>$('#load').classList.contains('gone')?clearInterval(t):q(),5200)}\nload().then(")
open('game.js','w').write(s)
h=open('index.html').read()
def q(a,b):
    global h;assert a in h,a;h=h.replace(a,b,1)
def cut(a,b,new):
    global h;i=h.index(a);j=h.index(b,i);h=h[:i]+new+h[j:]
bk=lambda t,a,extra='':f'<div class="hd"><h1>{t}</h1>{extra}<button class="mi" data-a="{a}">BACK</button></div>'
q('<button class="mi" data-a="play" id="pl">PLAY</button>','<p class="sm" id="v-ch"></p><button class="mi go" data-a="play" id="pl">PLAY</button>')
q('<button class="mi" data-a="chapters">CHAPTERS</button><button class="mi" data-a="settings">SETTINGS</button><button class="mi" data-a="archive">CREATURE ARCHIVE</button><button class="mi" data-a="credits">CREDITS</button><p class="sm" id="v-ch"></p>','<div class="two"><button class="mi" data-a="chapters">CHAPTERS</button><button class="mi" data-a="archive">CREATURES</button><button class="mi" data-a="settings">SETTINGS</button><button class="mi" data-a="credits">CREDITS</button></div>')
q('<section class="pg" id="pg-settings"><h1>SETTINGS</h1>','<section class="pg" id="pg-settings">'+bk('SETTINGS','back')+'<div id="sg">')
q('<p class="sm" id="d-diff"></p><p class="sm" id="how"></p><button class="mi" data-a="back">BACK</button>','</div><p class="sm" id="d-diff"></p><p class="sm" id="how"></p>')
cut('<section class="pg" id="pg-chapters">','<section class="pg" id="pg-archive">','<section class="pg" id="pg-chapters">'+bk('CHAPTERS','shut')+'<div id="cgrid"></div></section>\n')
q('<h1>CREATURE ARCHIVE</h1><div id="grid"></div><button class="mi" data-a="shut">BACK</button>',bk('CREATURES','shut','<p class="sm" id="acount"></p>')+'<div id="grid"></div>')
q('<h1>CREDITS</h1>',bk('CREDITS','shut'));q('Blender and Tripo</p><button class="mi" data-a="shut">BACK</button>','Blender and Tripo</p>')
q('<h1>PAUSED</h1>','<h1>PAUSED</h1><p class="sm" id="pz-o"></p>');q('class="mi" data-a="resume"','class="mi go" data-a="resume"')
q('<section class="pg" id="pg-dead"><h1>','<section class="pg" id="pg-dead"><div id="dcard"></div><p id="dwho"></p><h1>');q('<button class="mi" data-a="again">TRY AGAIN</button><button class="mi" data-a="menu">MAIN MENU</button></section>\n<section class="pg" id="pg-won">','<div class="btns"><button class="mi go" data-a="again">TRY AGAIN</button><button class="mi" data-a="menu">MAIN MENU</button></div></section>\n<section class="pg" id="pg-won">')
q('<button class="mi" data-a="nxt" id="nx"></button><button class="mi" data-a="again">PLAY AGAIN</button><button class="mi" data-a="menu">MAIN MENU</button>','<div class="btns"><button class="mi go" data-a="nxt" id="nx"></button><button class="mi" data-a="again">PLAY AGAIN</button><button class="mi" data-a="menu">MAIN MENU</button></div>')
q('<p id="msgload">Opening the gates&hellip;</p>','<p id="msgload">Opening the gates&hellip;</p><p class="sm" id="ltip"></p><button class="mi go" id="retry" style="display:none" onclick="location.reload()">TRY AGAIN</button>')
q('<i></i>Turn your phone sideways','<i></i><span>Turn your phone sideways</span>')
cut('<svg class="ov" id="grain"','<div class="ov" id="black">','<div class="ov" id="grain"></div>')
q('<button class="tb" id="run">','<div id="tut" class="ov"><div id="tu-m"><i></i><b>LEFT THUMB</b>Slide to walk. Push far to run.</div><div id="tu-l"><i></i><b>RIGHT THUMB</b>Slide to look around.</div></div>\n<button class="tb" id="run">')
q('@media(orientation:portrait) and (pointer:coarse)','@media(max-aspect-ratio:72/100) and (pointer:coarse)')
q('#grain{inset:-60px;opacity:.10;mix-blend-mode:overlay;','#grain{inset:-60px;opacity:.035;will-change:transform;')
q('/* pages */','''.hd{display:flex;align-items:center;gap:18px;width:100%;flex:none;margin-bottom:1vh}.hd h1{margin:0;flex:1}.hd p{padding:0}.hd .mi{color:var(--gold);border:1.5px solid rgba(255,191,85,.45);border-radius:26px;padding:0 22px;min-height:44px;font-size:17px}
.pg.on{animation:pgin .28s ease-out}@keyframes pgin{from{opacity:0}to{opacity:1}}.mi:active{transform:scale(.97)}
.mi.go{background:linear-gradient(#a51d13,#6d0f0a);color:#fbe7c0;border-radius:6px;padding:0 26px;min-height:50px!important;margin:.6vh 0 .8vh 8px;box-shadow:0 0 0 1.5px #d8552f inset,0 6px 22px rgba(0,0,0,.6)}@media(hover:hover){.mi.go:hover{color:#fff}}
#pg-title .mi.go{padding:0 26px}#sg .row .mi[data-a$="-"],#sg .row .mi[data-a$="+"]{flex:none;width:44px;height:44px;padding:0;justify-content:center;border:1.5px solid rgba(255,191,85,.4);border-radius:50%;font:600 22px system-ui,sans-serif}
.two{display:grid;grid-template-columns:auto auto;column-gap:26px;justify-content:start}#pg-title #v-ch{color:var(--gold);padding:0 8px;letter-spacing:.02em}
#pg-settings,#pg-settings.on{background:rgba(5,2,2,.72)}#sg{display:grid;grid-template-columns:repeat(auto-fit,minmax(330px,1fr));column-gap:4vw;row-gap:.4vh;width:min(980px,100%)}#sg .row{font-size:clamp(15px,4.3vh,20px);padding:.3vh 4px;min-height:48px}#sg .row span{flex:0 0 136px;width:auto;line-height:1.15}#sg .row .mi{font-size:inherit}#sg .bar{flex:1;width:auto;min-width:60px}#pg-settings .sm{padding:.5vh 4px;max-width:none}
#pg-chapters.on,#pg-credits.on{justify-content:flex-start}#cgrid{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;width:min(1080px,100%);margin:auto 0}.cc{position:relative;border:1.5px solid #4a3524;border-radius:6px;background:#120a08 center/cover;aspect-ratio:2.05;color:var(--cream);text-align:left;padding:8px 12px;display:flex;flex-direction:column;justify-content:flex-end;cursor:pointer;font-family:inherit;min-width:0;text-shadow:0 1px 4px #000}.cc.now{border-color:var(--gold)}.cc:active{transform:scale(.98)}.cc small{font-size:11px;font-weight:600;color:#e0b56a}.cc b{font:400 clamp(14px,4.3vh,21px)/1.12 Rye,serif}.cc em{font:600 11px/1.3 system-ui,sans-serif;color:#e8806c;min-height:14px}@media(max-aspect-ratio:1/1){#cgrid{grid-template-columns:repeat(2,1fr)}}
#grid{grid-template-columns:repeat(6,1fr);width:min(860px,100%,calc((100vh - 150px)*3));margin:auto}.cd{font-size:clamp(9.5px,2.9vh,13px)}.cd i{filter:brightness(.22) grayscale(1) blur(1.5px);background-color:#2a1c16}.cd b{white-space:nowrap}@media(max-aspect-ratio:1/1){#grid{grid-template-columns:repeat(3,1fr);width:100%}}
#pz-o{color:var(--gold)}#pg-dead>*{position:relative}#pg-dead #dcard{position:absolute;inset:0;background:center 22%/cover no-repeat;opacity:.34;animation:dz 9s ease-out both;-webkit-mask:radial-gradient(ellipse at 50% 45%,#000 10%,transparent 72%);mask:radial-gradient(ellipse at 50% 45%,#000 10%,transparent 72%)}@keyframes dz{from{transform:scale(1);opacity:0}25%{opacity:.34}to{transform:scale(1.14)}}#dwho{font:400 15px Rye,serif;letter-spacing:.06em;color:var(--gold);margin-bottom:.8vh}#pg-dead h1{font-size:clamp(30px,13vh,72px);text-shadow:0 2px 18px #000}#pg-dead .sm{color:#eadcbc;text-shadow:0 1px 6px #000}
.btns{display:flex;flex-wrap:wrap;gap:14px;align-items:center;justify-content:center;animation:bt .5s .5s both}@keyframes bt{from{opacity:0;pointer-events:none}to{opacity:1;pointer-events:auto}}
#load{padding:20px}#ltip{text-align:center;min-height:3em;max-width:52ch;color:#97876a}
#tut{display:flex;opacity:0;transition:opacity .5s}#tut.on{opacity:1}#tut div{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;text-align:center;font-size:15px;color:#f0e4cc;text-shadow:0 1px 6px #000;padding:20vh 16px 0;transition:opacity .4s}#tut div:last-child{padding-right:120px;padding-top:0}#tut b{font:400 18px Rye,serif;color:var(--gold)}#tut .ok{opacity:.15}#tut i{width:52px;height:52px;border-radius:50%;border:2px solid var(--gold);background:rgba(255,191,85,.16);animation:th 1.7s ease-in-out infinite;margin-bottom:6px}#tu-l i{animation-name:tl}@keyframes th{0%,100%{transform:translateY(10px)}50%{transform:translateY(-14px)}}@keyframes tl{0%,100%{transform:translateX(-22px)}50%{transform:translateX(22px)}}body:not([data-s=play]) #tut{opacity:0}
@media(prefers-reduced-motion:reduce){.pg.on,#pg-dead #dcard,#tut i{animation:none}}
/* pages */''')
h=h.replace('<b>PART TWO</b>','')
open('index.html','w').write(h)
