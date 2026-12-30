import asyncio,json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        g=await b.new_page(viewport=dict(width=320,height=180));g.on('pageerror',lambda e:print('ERR',str(e)[:600]))
        await g.goto('http://localhost:8123/?test&touch');await g.wait_for_function("document.body.dataset.s=='title'",timeout=120000);await g.add_script_tag(path='bot.js');await g.evaluate("G.hands=true")
        for n in 'spider spiderrun flee'.split():
            for d in ((0,1,2) if n.startswith('final') else (1,)):print(d,json.dumps(await g.evaluate(f"(window.DD={d},bot('{n}'))")))
        for k in range(8):print(json.dumps(await g.evaluate(f"(window.DD={[1,1,1,1,0,0,2,2][k]},bot('full'))")))
        await b.close()
asyncio.run(main())
