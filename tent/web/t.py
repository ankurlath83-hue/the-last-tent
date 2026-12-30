import asyncio,sys,json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        c=await b.new_context(viewport=dict(width=844,height=390),device_scale_factor=1,has_touch=True,is_mobile=True);g=await c.new_page()
        g.on('console',lambda m:print('LOG',m.type,m.text[:400]) if m.type in('error','warning') and 'GPU stall' not in m.text else None);g.on('pageerror',lambda e:print('ERR',str(e)[:600]))
        await g.goto('http://localhost:8123/?test&touch');
        await g.wait_for_function("document.body.dataset.s=='title'||document.querySelector('#msgload').textContent.includes('Could')",timeout=120000);await g.wait_for_timeout(6000);await g.screenshot(path='s0.png')
        print(await g.evaluate("[document.body.dataset.s,document.querySelector('#msgload').textContent,R.info.render.triangles,R.info.render.calls]"))
        await g.evaluate("S.gfx=2;start();G.hands=true")
        V=[('s1','P.x=-7.9;P.y=.7;P.yaw=Math.atan2(-3.3,8.4)'),('s2','P.x=-11;P.y=9;P.yaw=-1.57'),('s3','P.x=-14.5;P.y=10;P.yaw=Math.atan2(-4,-6.5)'),('s4','P.x=14.2;P.y=-4;P.yaw=Math.atan2(-5,5.8)'),('s5','P.x=14.6;P.y=7.6;P.yaw=.15;clown.x=17.2;clown.y=8;clown.yaw=3.2'),]
        for n,js in V:
            await g.evaluate("(()=>{const {clown,spd,pup,cen}=B();"+js+";for(let i=0;i<3;i++)tickAll(.02);clown.place();draw(1)})()");await g.screenshot(path=n+'.png')
        await b.close()
asyncio.run(main())
