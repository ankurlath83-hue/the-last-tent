import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        c=await b.new_context(viewport=dict(width=480,height=222),has_touch=True,is_mobile=True);g=await c.new_page();g.on('pageerror',lambda e:print('ERR',str(e)[:900]));g.on('response',lambda r:print('HTTP',r.status,r.url) if r.status>=400 else None)
        rdy=lambda:g.wait_for_function("document.body.dataset.s=='title'",timeout=90000)
        await g.goto('http://localhost:8123/?test');await rdy();await g.evaluate("G.hands=1;0")
        E=g.evaluate;print('chapter',await E("document.querySelector('#v-ch').textContent"))
        run="const go=(s,f)=>{for(let i=0;i<s*30&&!G.over;i++){f&&f(i);tickAll(1/30)}};const bg=()=>{S.diff=1;start();const M=B().men,w=B().whl;M.forEach((m,i)=>{m.x=-28+i*.9;m.y=-28});G.time=10;return[M,w]};"
        T=lambda n,js:E("()=>{"+run+js+"}")
        async def t(n,js):print(n,await T(n,js))
        await t('stare 15 s, moved:',"const[M]=bg();M[0].x=5;M[0].y=-14;P.x=0;P.y=-14;P.yaw=0;const x=M[0].x;go(15,()=>{P.yaw=0;P.pitch=0});return[M[0].x-x,G.over]")
        await t('stare at the floor, caught by:',"const[M]=bg();M[0].x=5;M[0].y=-14;P.x=0;P.y=-14;let k=0;go(15,()=>{P.yaw=0;P.pitch=-1.3;k++});return[G.who,(k/30).toFixed(1)]")
        await t('back turned, caught by:',"const[M]=bg();M[0].x=5;M[0].y=-14;P.x=0;P.y=-14;let k=0;go(20,()=>{P.yaw=3.14;P.pitch=0;k++});return[G.who,(k/30).toFixed(1)]")
        await t('bubble, then caught:',"const[M]=bg();M[0].x=5;M[0].y=-14;P.x=-18.2;P.y=-16.3;tickAll(.03);const n=G.near&&G.near[0];inp.use=true;go(2);const b=G.bub;M[0].x=5;M[0].y=-14;P.x=0;P.y=-14;let s=0;go(8,()=>{P.yaw=3.14;s=s||(b&&!G.bub)});return[n,b,'saved',s,'over',G.over,'again',G.near&&G.near[0]]")
        await t('on the rail, caught by:',"bg();P.x=0;P.y=-8.4;let k=0;go(40,()=>{P.x=0;P.y=-8.4;k++});return[G.who,(k/30).toFixed(1)]")
        await t('at the carousel switch 40 s, over:',"bg();go(40,()=>{P.x=0;P.y=6.03;P.yaw=-1.57});return[G.over,G.near&&G.near[0]]")
        await t('shutter shut, y reached:',"bg();P.x=0;P.y=19;P.yaw=1.57;keys.KeyW=1;go(5,()=>{P.yaw=1.57});keys.KeyW=0;return P.y.toFixed(2)")
        await t('after the 4th switch, standing still:',"bg();for(const i of[0,1,2,3]){P.x=I_().brk[i][3];P.y=I_().brk[i][4];tickAll(.03);inp.use=true;tickAll(.03)}const f=G.fuses;let k=0;go(40,()=>k++);return[f,G.gen,G.who,(k/30).toFixed(1)]")
        await E("G.over=0;document.querySelector('[data-a=menu]').click();G.hands=0;0");await g.wait_for_timeout(600);await g.tap('#pg-title [data-a=ch]');await g.wait_for_timeout(1500);await rdy();print('switched to',await E("[document.querySelector('#v-ch').textContent,B().clown?1:0,location.href]"))
        await g.tap('#pg-title [data-a=play]');await g.wait_for_timeout(2500);print('circus',await E("[G.mode,G.time.toFixed(1),document.querySelector('#obj').textContent]"));await g.screenshot(path='pk/s_circ.png')
        await b.close()
asyncio.run(main())
