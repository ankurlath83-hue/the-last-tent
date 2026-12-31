import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required'])
        c=await b.new_context(viewport=dict(width=844,height=390));g=await c.new_page();g.on('pageerror',lambda e:print('ERR',str(e)[:400]))
        # record every sound that is really started, by its length
        await g.add_init_script("window.LOGS=[];const o=AudioBufferSourceNode.prototype.start;AudioBufferSourceNode.prototype.start=function(...a){LOGS.push([this.buffer.duration.toFixed(2),+(window.G?G.time:0).toFixed(1)]);return o.apply(this,a)}")
        for ch in range(6):
            await g.goto(f'http://localhost:8123/?test&touch&ch={ch}');await g.wait_for_function("document.body.dataset.s=='title'",timeout=120000);await g.evaluate("G.hands=1;0");await g.evaluate("document.querySelector('[data-a=chapters]').click();document.querySelector('[data-a=back]')?.click();0");await g.mouse.click(120,180);await g.wait_for_timeout(5000)
            print(ch,await g.evaluate("""()=>{start();LOGS.length=0;for(let i=0;i<2600&&!G.over;i++){P.stam=1;tickAll(.05);if(G.mode!=='play')break}return [LOGS.length,G.time.toFixed(0),!!G.over,LOGS.filter(l=>['6.02','6.08','6.06','2.09','2.92','2.47','5.73','4.60','5.01','5.10'].some(d=>Math.abs(d-l[0])<.06)).map(l=>l.join('@')).join(' ')]}"""))
        await b.close()
asyncio.run(main())
