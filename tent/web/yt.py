import asyncio,sys,json
from playwright.async_api import async_playwright
shots=json.loads(sys.argv[1]);W,H=int(sys.argv[2]) if len(sys.argv)>2 else 844,int(sys.argv[3]) if len(sys.argv)>3 else 390
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        g=await b.new_page(viewport=dict(width=W,height=H));g.on('pageerror',lambda e:print('ERR',str(e)[:900]));g.on('console',lambda m:print('LOG',m.text[:900]) if m.type in('error','warning') and 'GPU stall' not in m.text else None);g.on('response',lambda r:print('HTTP',r.status,r.url) if r.status>=400 else None)
        await g.goto('http://localhost:8123/?test&touch&ch=5')
        try:await g.wait_for_function("document.body.dataset.s=='title'",timeout=90000)
        except Exception as e:print('no title',await g.evaluate("document.querySelector('#msgload').textContent"));return
        await g.evaluate("G.hands=1;0")
        for i,(js,n) in enumerate(shots):
            r=await g.evaluate("()=>{"+js+";document.querySelector('#black').style.opacity=0;return R.info.render.calls+' calls '+R.info.render.triangles+' tris'}");print(n,r);await g.screenshot(path=f'as/s_{n}.png')
        await b.close()
asyncio.run(main())
