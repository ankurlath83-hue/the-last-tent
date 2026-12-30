import asyncio,json,sys,collections
from playwright.async_api import async_playwright
N=int(sys.argv[1])
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        g=await b.new_page(viewport=dict(width=320,height=180));g.on('pageerror',lambda e:print('ERR',str(e)[:600]));await g.goto('http://localhost:8123/?ch=1&test&touch');await g.wait_for_function("document.body.dataset.s=='title'",timeout=120000);await g.add_script_tag(path='bot2.js');await g.evaluate("G.hands=true")
        for D in range(3):
            r=[await g.evaluate(f"game({D},{.35+.05*(i%8)})") for i in range(N)];[print('  ',json.dumps(x)) for x in r if x['res']=='by1'] if D==1 else 0;w=[x for x in r if x['res']=='WON'];print(['Easy','Normal','Hard'][D],dict(collections.Counter(x['res'] for x in r)),'fuses avg',sum(x['fuses'] for x in r)/N,'chases',sum(x['chases'] for x in r)/N,'win time',sum(x['t'] for x in w)//max(1,len(w)),'avg t',sum(x['t'] for x in r)//N)
        await b.close()
asyncio.run(main())
