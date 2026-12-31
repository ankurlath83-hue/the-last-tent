import asyncio,sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required'])
        c=await b.new_context(viewport=dict(width=844,height=390));g=await c.new_page();g.on('pageerror',lambda e:print('ERR',str(e)[:400]));g.on('console',lambda m:print('CON',m.text[:300]) if m.type=='error' else 0)
        for ch in range(6):
            await g.goto(f'http://localhost:8123/?test&touch&ch={ch}');await g.wait_for_function("document.body.dataset.s=='title'",timeout=120000);await g.evaluate("G.hands=1;0")
            # natural run: which hauntings come by themselves, and when
            print(ch,await g.evaluate("""()=>{start();const L=[];let was=null;for(let i=0;i<4800&&!G.over;i++){inp.my=(i>>6)&1?.6:0;if(i%90==0)P.yaw+=1.3;tickAll(.05);if(HT.H.n!==was){was=HT.H.n;if(was)L.push(was+'@'+G.time.toFixed(0))}if(G.mode!=='play')break}return [G.time.toFixed(0),!!G.over,G.who,L.join(' ')]}"""))
            for k in ('figure','face'):
                r=await g.evaluate("""k=>{start();inp.my=0;for(let i=0;i<260;i++){G.msgT=0;tickAll(.05)}if(G.intro)G.intro=0;HT.H.n=null;let ok=false,w=0;for(let j=0;j<30&&!ok;j++){P.yaw+=.4;ok=HT.hauntStart(k)}const T=k==='face'?2.62:1.6;for(let i=0;i<T/.02;i++){tickAll(.02);if(!HT.H.n)break}for(let i=0;i<3;i++)draw(.02);return [k,ok,HT.H.n,HT.H.on,HT.H.q.toFixed(2),G.over,HT.hNear().toFixed(1)]}""",k)
                print('  ',r);await g.screenshot(path=f'h_{ch}_{k}.png')
        await b.close()
asyncio.run(main())
