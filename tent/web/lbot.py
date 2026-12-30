import asyncio,json,sys
from playwright.async_api import async_playwright
N=int(sys.argv[1]);SK=json.loads(sys.argv[2])
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        g=await b.new_page(viewport=dict(width=420,height=200));g.on('pageerror',lambda e:print('ERR',str(e)[:900]));await g.goto('http://localhost:8123/?test&touch&ch=2');await g.wait_for_function("document.body.dataset.s=='title'",timeout=90000);await g.evaluate("G.hands=1;0");await g.evaluate(open('lb/botl.js').read()+";0")
        for D in(0,1,2):
            w=[];c={}
            for i in range(N):
                r=await g.evaluate("([d,s])=>gameL(d,s)",[D,SK]);w.append(r);k='win' if r['win'] else 'caught' if r['who'] else 'TIME';c[k]=c.get(k,0)+1
                if k=='TIME':print('STUCK',r)
            print(D,c,'reached lift call',sum('c' in r['log'] for r in w),'| e.g.',str(w[0])[:170])
        await b.close()
asyncio.run(main())
