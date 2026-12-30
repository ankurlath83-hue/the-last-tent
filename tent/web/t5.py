import asyncio
from playwright.async_api import async_playwright
Vs=[('hide',"start();c.clown.x=16;c.clown.y=4;P.x=20.4;P.y=4;inp.use=true;tickAll(.03);setst(3);G.lost=0;for(let i=0;i<150&&G.lost<1;i++)tickAll(.03);G.msgT=0;hudx();draw(3)"),
('gate',"start();P.x=0;P.y=9.8;P.yaw=1.57;G.gen=true;G.gate=.99;c.clown.x=-19;tickAll(.03);G.msgT=0;hudx();draw(3)"),
('end1',"G.gate=1;P.y=15.7;tickAll(.03);for(let i=0;i<34;i++)tickAll(.03);draw(3)"),
('end2',"for(let i=0;i<205;i++)tickAll(.03);draw(3)"),('won',"for(let i=0;i<100;i++)tickAll(.03);draw(3)")]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        c=await b.new_context(viewport=dict(width=844,height=390),device_scale_factor=1,has_touch=True,is_mobile=True);g=await c.new_page()
        g.on('pageerror',lambda e:print('ERR',str(e)[:600]));await g.goto('http://localhost:8123/?test&touch');await g.wait_for_function("document.body.dataset.s=='title'",timeout=120000);await g.evaluate("G.hands=true;S.gfx=2;window.c=B();window.hudx=()=>tickAll(0)")
        for n,js in Vs:
            await g.evaluate("(()=>{"+js+"})()");await g.wait_for_timeout(450);await g.screenshot(path=f'p_{n}.png')
        await b.close()
    from PIL import Image
    c=Image.new('RGB',(3*640,2*296))
    for i,(n,_) in enumerate(Vs):c.paste(Image.open(f'p_{n}.png').convert('RGB').resize((640,296)),((i%3)*640,i//3*296))
    c.save('v.jpg',quality=88)
asyncio.run(main())
