import asyncio,json
from playwright.async_api import async_playwright
JS='''(D)=>{const {clown,spd}=B(),dt=1/40,out=[];for(const plan of ['walk','runin','bait']){for(const wait of [0,.35,.8]){S.diff=D;start();G.hands=true;clown.x=18;clown.y=10;P.x=-13.6;P.y=-7.5;G.sT=9;let t=0,near=9;
const go=(pts)=>{for(const p of pts){let g=0;while(!G.over&&g++<600){const d=Math.hypot(p[0]-P.x,p[1]-P.y);if(d<.35)break;P.yaw=Math.atan2(p[1]-P.y,p[0]-P.x);inp.my=1;inp.run=!!p[2];tickAll(dt);t+=dt;if(G.ss===2)near=Math.min(near,G.sd)}if(p[3]){inp.my=0;for(let q=0;q<wait/dt;q++){tickAll(dt);t+=dt}inp.use=true;tickAll(dt)}}};
if(plan==='runin')go([[-18.4,-10.6,1,1],[-13.6,-7.6,1],[-11,-7.5,1]]);
if(plan==='walk')go([[-18.4,-10.6,0,1],[-13.6,-7.6,0],[-11,-7.5,0]]);
if(plan==='bait'){go([[-15.4,-8.2,0],[-13.6,-7.5,1],[-11,-7.5,1]]);go([[-13.6,-7.5,1],[-18.4,-10.6,1,1],[-13.6,-7.6,1],[-11,-7.5,1]])}
out.push([plan,wait,G.over?'caught':'ok',G.fuses,+near.toFixed(1),+t.toFixed(1)].join(' '))}}return out}'''
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        g=await b.new_page(viewport=dict(width=320,height=180));await g.goto('http://localhost:8123/?test&touch');await g.wait_for_function("document.body.dataset.s=='title'",timeout=120000);await g.evaluate("G.hands=true")
        for D in range(3):print(D,await g.evaluate(JS,D))
        print(await g.evaluate("[-18.8,-18.4].map(x=>[-11.9,-11.2,-10.6].map(y=>room(x,y).toFixed(2)))"))
        await b.close()
asyncio.run(main())
