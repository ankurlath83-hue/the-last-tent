import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        c=await b.new_context(viewport=dict(width=560,height=259),has_touch=True,is_mobile=True);g=await c.new_page();g.on('pageerror',lambda e:print('ERR',str(e)[:900]));g.on('response',lambda r:print('HTTP',r.status,r.url) if r.status>=400 else None);E=g.evaluate
        rdy=lambda:g.wait_for_function("document.body.dataset.s=='title'",timeout=90000)
        await g.goto('http://localhost:8123/?test');await rdy();print('first menu',await E("[...document.querySelectorAll('#pg-title .mi')].filter(e=>e.offsetParent).map(e=>e.textContent).join(' | ')"))
        await E("S.gfx=1;S.bri=4;R.setPixelRatio(.2);0");await g.tap('[data-a=settings]');await g.wait_for_timeout(200);await g.screenshot(path='ar/s_set.png');await g.tap('#pg-settings [data-a=diff]');await g.tap('#v-fl');print('settings',await E("[S.diff,S.fl]"));await g.tap('#pg-settings [data-a=back]')
        await g.tap('#pg-title [data-a=chapters]');await g.wait_for_timeout(200);await g.screenshot(path='ar/s_chap.png');await g.tap('#pg-chapters [data-a=shut]')
        await E("S.seen=[4,5,1]");await g.tap('#pg-title [data-a=archive]');await g.wait_for_timeout(500);await g.screenshot(path='ar/s_arch.png');await g.tap('[data-a=card4]');await g.wait_for_timeout(700);await g.screenshot(path='ar/s_card.png');await g.tap('[data-a=cardx]');await g.tap('#pg-archive [data-a=shut]')
        await g.tap('#pl');await g.wait_for_timeout(900);print('intro',await E("[G.mode,G.intro>0]"));await E("inp.use=true;0");await g.wait_for_timeout(900);print('after skip',await E("G.intro"))
        await E("P.x=0;P.y=-18;0");await g.wait_for_timeout(700);print('button',await E("document.querySelector('#use').textContent"));await g.tap('#use');await g.wait_for_timeout(300)
        for i,n in enumerate([1,9,0,8]):
            for k in range(n):await (g.tap(f'[data-a=u{i}]') if i==0 else E(f"document.querySelector('[data-a=u{i}]').click()"))
            if i==1:await g.screenshot(path='ar/s_lock.png')
        await g.wait_for_timeout(1500);print('lock',await E("[G.mode,G.open,JSON.stringify(arrT.sc())]"))
        await E("P.x=3.2;P.y=-13.2;0");await g.wait_for_timeout(900);print('button',await E("document.querySelector('#use').textContent"));await g.tap('#use');await g.wait_for_timeout(500);await g.screenshot(path='ar/s_note.png');await g.tap('[data-a=noteok]');await g.wait_for_timeout(300)
        await g.tap('#dk');await g.wait_for_timeout(900);print('duck',await E("[P.cr,P.eye.toFixed(2),G.mode]"))
        await E("arrT.tk();0");await g.wait_for_timeout(300);await g.reload();await rdy();print('menu after reload',await E("[...document.querySelectorAll('#pg-title .mi')].filter(e=>e.offsetParent).map(e=>e.textContent).join(' | ')"));await g.tap('#pl');await g.wait_for_timeout(1200);print('continued',await E("[G.cp,G.key,G.open,P.x.toFixed(0),P.y.toFixed(0),S.diff,S.fl]"))
        await E("caught(1);0");await g.wait_for_timeout(4500);print('death page',await E("[G.mode,document.querySelector('#tip').textContent.slice(0,40)]"));await g.tap('#pg-dead [data-a=again]');await g.wait_for_timeout(800);print('again',await E("[G.mode,G.cp,G.key]"))
        await g.tap('#pz');await g.tap('#pg-pause [data-a=menu]');await g.wait_for_timeout(300)
        for n,o in((2,'SAMPLES'),(0,'SWITCHES'),(1,'FUSES')):
            await g.tap('#pg-title [data-a=chapters]');await g.tap(f'[data-a=go{n}]');await g.wait_for_timeout(1500);await rdy();await E("S.gfx=1;0");await g.tap('#pl');await g.wait_for_timeout(1500);print('chapter',n,await E("[S.ch,G.mode,document.querySelector('#obj').textContent]"));await g.tap('#pz');await g.tap('#pg-pause [data-a=menu]');await g.wait_for_timeout(300)
        await b.close()
asyncio.run(main())
