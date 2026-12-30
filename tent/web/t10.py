import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        g=await b.new_page(viewport=dict(width=420,height=200));await g.goto('http://localhost:8123/?test&touch&ch=2');await g.wait_for_function("document.body.dataset.s=='title'",timeout=90000);await g.evaluate("G.hands=1;0");await g.evaluate(open('lb/botl.js').read()+";0")
        print(await g.evaluate("()=>{const w=B().crw;S.diff=1;labT.clearLab();start();G.time=9;let k=0;P.x=-4;P.y=-7.6;for(let i=0;i<150&&!G.k;i++){w.x=2;w.y=-8;G.goal=[2,-8];G.kt=0;G.kq=9;P.yaw=0;inp.my=1;tickAll(1/30);k++}inp.my=0;return['walk heard at',(w.x-P.x).toFixed(1),'state',G.k]}"))
        for i in range(24):
            r=await g.evaluate("gameL(2,{careful:0,sense:0,run:1,wait:[2.6,13.4]})")
            if not r['win'] and not r['who']:print(r,await g.evaluate("[G.near&&G.near[0],B().crw.x,B().crw.y,G.k,G.gate,G.kt,P.stam,P.vx,P.vy,path(P.x,P.y,0,17.3,.36).slice(0,3)]"));break
        await b.close()
asyncio.run(main())
