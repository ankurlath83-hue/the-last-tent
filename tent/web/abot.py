import asyncio,json,sys
from playwright.async_api import async_playwright
N=int(sys.argv[1]);SK=json.loads(sys.argv[2])
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        g=await b.new_page(viewport=dict(width=420,height=200));g.on('pageerror',lambda e:print('ERR',str(e)[:900]));await g.goto('http://localhost:8123/?test&touch&ch=3');await g.wait_for_function("document.body.dataset.s=='title'",timeout=90000);await g.evaluate("G.hands=1;0");await g.evaluate(open('ar/bota.js').read()+";0")
        for D in(0,1,2):
            w=[];c={}
            for i in range(N):
                r=await g.evaluate("([d,s])=>gameA(d,s)",[D,SK]);w.append(r);k='win' if r['win'] else {1:'balloon',7:'widow'}[r['who']] if r['who'] else 'TIME';c[k]=c.get(k,0)+1
                if k=='TIME':print('STUCK',r)
            print(D,c,'power on',sum('P' in r['log'] for r in w),'| e.g.',str(w[0])[:260])
        await b.close()
asyncio.run(main())
