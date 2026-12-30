import os,hashlib,json
F=['./','index.html','game.min.js','manifest.webmanifest']+sorted(os.path.join(d,f) for d,_,fs in os.walk('a') for f in fs);h=hashlib.sha1()
for f in F[1:]:h.update(open(f,'rb').read())
open('sw.js','w').write('const V="tent-%s",F=%s;\nself.addEventListener("install",e=>e.waitUntil(caches.open(V).then(c=>c.addAll(F)).then(()=>self.skipWaiting())));\nself.addEventListener("activate",e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n.startsWith("tent-")&&n!==V).map(n=>caches.delete(n)))).then(()=>self.clients.claim())));\nself.addEventListener("fetch",e=>{if(e.request.method!=="GET")return;e.respondWith(caches.match(e.request,{ignoreSearch:true}).then(r=>r||fetch(e.request)))});\n'%(h.hexdigest()[:10],json.dumps(F)))
