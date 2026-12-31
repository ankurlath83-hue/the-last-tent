# every file gets its own fingerprint, so an update downloads only what changed
import os,hashlib,json,re
H=lambda f:hashlib.sha1(open(f,'rb').read()).hexdigest()[:8]
L={os.path.join(d,f):None for d,_,fs in os.walk('a') for f in fs};L={f:H(f) for f in sorted(L)};J=H('game.min.js')
h=open('index.html').read();h=re.sub(r'<script>window\.AV=.*?</script>\n','',h,flags=re.S);h=re.sub(r'src="game\.min\.js[^"]*"',f'src="game.min.js?v={J}"',h)
h=h.replace('<script src="game.min.js','<script>window.AV='+json.dumps(L,separators=(',',':'))+'</script>\n<script src="game.min.js',1);open('index.html','w').write(h)
open('sw.js','w').write('const C="tent-files",J="game.min.js?v=%s",L=%s;\n'%(J,json.dumps(L,separators=(',',':')))+'''const url=p=>new URL(p,self.registration.scope).href,want=()=>Object.keys(L).map(p=>url(p+"?h="+L[p]));
self.addEventListener("install",e=>e.waitUntil(caches.open(C).then(async c=>{const r=await fetch(url("index.html"),{cache:"reload"});if(!r.ok)throw 0;await c.put(url("index.html"),r);if(!await c.match(url(J)))await c.add(url(J));await c.add(url("manifest.webmanifest"))}).then(()=>self.skipWaiting())));
self.addEventListener("activate",e=>e.waitUntil((async()=>{for(const k of await caches.keys())if(k.startsWith("tent-")&&k!==C)await caches.delete(k);const c=await caches.open(C),ok=new Set([...want(),url("index.html"),url(J),url("manifest.webmanifest")]);for(const q of await c.keys())if(!ok.has(q.url))await c.delete(q);await self.clients.claim()})()));
let busy=false;async function rest(){if(busy)return;busy=true;try{const c=await caches.open(C);for(const u of want())if(!await c.match(u)){const r=await fetch(u);if(r.ok)await c.put(u,r);await new Promise(q=>setTimeout(q,150))}}catch(e){}busy=false}
self.addEventListener("message",e=>{if(e.data==="rest")e.waitUntil(rest())});
async function page(e){const c=await caches.open(C),net=fetch(e.request.url,{cache:"no-cache"}).then(async r=>{if(r.ok)await c.put(url("index.html"),r.clone());return r});net.catch(()=>{});const slow=new Promise(q=>setTimeout(q,3500)).then(()=>c.match(url("index.html")));try{return await Promise.race([net,slow.then(r=>r||net)])}catch(x){return await c.match(url("index.html"))||Response.error()}}
async function file(e,u){const c=await caches.open(C),p=u.href.slice(self.registration.scope.length).split("?")[0];if(!u.search&&L[p])u=new URL(p+"?h="+L[p],self.registration.scope);const m=await c.match(u.href);if(m)return m;const r=await fetch(u.href);if(r.ok&&/[?&][hv]=/.test(u.search)){const k=r.clone();e.waitUntil(c.put(u.href,k))}return r}
self.addEventListener("fetch",e=>{const u=new URL(e.request.url);if(e.request.method!=="GET"||!u.href.startsWith(self.registration.scope))return;if(e.request.mode==="navigate")e.respondWith(page(e));else e.respondWith(file(e,u).catch(()=>caches.match(e.request,{ignoreSearch:true}).then(r=>r||Response.error())))});
''')
