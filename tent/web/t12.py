import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        c=await b.new_context(viewport=dict(width=700,height=324),has_touch=True,is_mobile=True);g=await c.new_page();g.on('pageerror',lambda e:print('ERR',str(e)[:900]));E=g.evaluate
        await g.goto('http://localhost:8123/?test');await g.wait_for_function("document.body.dataset.s=='title'",timeout=90000);await E("S.gfx=1;start();inp.use=true;0");await g.wait_for_timeout(1500)
        await E("P.x=0;P.y=-18;0");await g.wait_for_timeout(900);print(await E("[G.near&&G.near[0],G.intro]"))
        print(await E("(()=>{const r=document.querySelector('#use').getBoundingClientRect(),e=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return[r.x,r.y,r.width,r.height,e.id,e.className]})()"))
        try:await g.tap('#use',timeout=8000)
        except Exception as e:print(str(e)[:900])
        print('mode',await asyncio.wait_for(E("G.mode"),8))
        await b.close()
asyncio.run(main())
