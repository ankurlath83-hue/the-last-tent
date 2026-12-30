import asyncio,sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        c=await b.new_context(viewport=dict(width=480,height=222),has_touch=True,is_mobile=True);g=await c.new_page();g.on('pageerror',lambda e:print('ERR',str(e)[:900]));g.on('response',lambda r:print('HTTP',r.status,r.url) if r.status>=400 else None)
        rdy=lambda:g.wait_for_function("document.body.dataset.s=='title'",timeout=90000);E=g.evaluate
        await g.goto('http://localhost:8123/?test&ch=2');await rdy();await E("G.hands=1;0")
        run="const L=labT,go=(s,f)=>{for(let i=0;i<s*30&&!G.over;i++){f&&f(i);tickAll(1/30)}};const bg=()=>{S.diff=1;L.clearLab();start();G.time=9;const w=B().crw;return w};const st=(w,x,y)=>{w.x=x;w.y=y;w.path=null;G.k=0;G.kt=0;G.kq=99;G.goal=[x,y]};"
        async def t(n,js):print(n,await E("()=>{"+run+js+"}"))
        walkX="const wk=(m,k)=>{P.yaw=0;inp.my=m;inp.run=!!k};"
        await t('creep 4 s under it, state:',walkX+"const w=bg();P.x=-6;P.y=-8;let mx=0;go(4,()=>{st(w,-3,-8);wk(.55);mx=Math.max(mx,G.loud);if(G.k)mx=9});inp.my=0;return[mx,G.over,P.x.toFixed(1)]")
        await t('normal walk 3 m away, result:',walkX+"const w=bg();P.x=-6;P.y=-7.6;st(w,2,-8);let k=0,s=new Set;go(14,()=>{wk(P.x<4?.99:0);s.add(G.k);k++});inp.my=0;return[G.who,(k/30).toFixed(1),[...s].join()]")
        await t('bottle: it goes to',"const w=bg();P.x=-6;P.y=9;P.yaw=0;st(w,-5,10.4);G.kup=true;G.bot=1;w.x=2;w.y=-8;inp.thr=true;go(1.3);const h=G.heard&&G.heard.map(q=>+q.toFixed(1));go(7);return[G.bot,h,'state',G.k,'now',w.x.toFixed(1),w.y.toFixed(1)]")
        await t('locker holding breath:',"const w=bg();P.x=-5.4+.7;P.y=14.6;tickAll(.03);const n=G.near&&G.near[0];inp.use=true;tickAll(.03);G.saw2=false;G.heard=[-4,14];G.k=5;G.kt=0;G.kup=false;G.kz=0;w.x=2;w.y=14;w.path=null;let e=0;go(9,()=>{inp.hold=true;P.breath=1});inp.hold=false;return[n,!!P.hide,'over',G.over,'state',G.k]")
        await t('locker breathing:',"const w=bg();P.x=-5.4+.7;P.y=14.6;tickAll(.03);inp.use=true;tickAll(.03);G.heard=[-4,14];G.k=5;G.kt=0;G.kup=false;G.kz=0;w.x=2;w.y=14;w.path=null;go(9);return['who',G.who]")
        await t('rest room, it hunts me there 30 s:',"const w=bg();P.x=-13;P.y=2;G.heard=[-9,4];G.k=5;G.kup=false;G.kz=0;w.x=-9;w.y=6;w.path=null;let mn=99,ins=0;go(30,()=>{P.x=-13;P.y=2;mn=Math.min(mn,G.kd);if(L.SAFE(w.x,w.y))ins=1});return['over',G.over,'nearest',mn.toFixed(1),'came in',ins,'saved',!!L.sv()]")
        await t('lift without samples:',"bg();P.x=1.5;P.y=15.1;tickAll(.03);inp.use=true;tickAll(.03);return[G.near[0],G.call,G.msg]")
        await t('closed lift door stops me at y:',"bg();P.x=0;P.y=14;P.yaw=1.57;inp.my=1;go(4);inp.my=0;return P.y.toFixed(2)")
        await t('it keeps moving: places in 3 min',"const w=bg();P.x=-13;P.y=2;let s=new Set,far=0,lx=w.x,ly=w.y,still=0;go(180,i=>{P.x=-13;P.y=2;s.add((w.x/5|0)+','+(w.y/5|0));if(i%300===299){if(Math.hypot(w.x-lx,w.y-ly)<.5)still++;lx=w.x;ly=w.y}});return[s.size,'stuck checks',still]")
        # save and come back
        await E("()=>{"+run+"bg();G.jar[1]=1;G.placed=0;P.x=-13;P.y=2;go(.3);G.bot=2;}");await E("()=>{G.jar=[2,1,0];G.placed=1;P.x=-9;tickAll(.03);P.x=-13;tickAll(.03)}");await g.reload();await rdy();print('after reload:',await E("[document.querySelector('#pl').textContent,getComputedStyle(document.querySelector('#so')).display]"))
        await g.tap('#pl');await g.wait_for_timeout(1200);print('continued with',await E("[G.jar.join(),G.placed,P.x.toFixed(0),document.querySelector('#obj').textContent]"))
        await E("G.bot=2;0");await g.wait_for_timeout(300);await g.tap('#thr');await g.wait_for_timeout(1500);print('throw button, bottles left',await E("G.bot"))
        s=await c.new_cdp_session(g);T=lambda t,pts:s.send('Input.dispatchTouchEvent',dict(type=t,touchPoints=[dict(x=x,y=y,id=0) for x,y in pts]))
        await T('touchStart',[(90,150)]);await T('touchMove',[(90,122)]);await g.wait_for_timeout(1500);print('gentle stick, speed',await E("Math.hypot(P.vx,P.vy).toFixed(2)"));await T('touchEnd',[])
        await b.close()
asyncio.run(main())
