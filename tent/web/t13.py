import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        c=await b.new_context(viewport=dict(width=844,height=390));g=await c.new_page();g.on('pageerror',lambda e:print('ERR',str(e)[:500]))
        async def go(ch):
            await g.goto(f'http://localhost:8123/?test&touch&ch={ch}');await g.wait_for_function("document.body.dataset.s=='title'",timeout=120000);await g.evaluate("G.hands=1;0")
        J=lambda n,js:g.evaluate("()=>{"+js+"}")
        await go(4)
        print('cover+save',await J('',"""mirT.clearMir();start();for(let i=0;i<9;i++)tickAll(.05);const m=B().mirs;P.x=m[7].x;P.y=m[7].y+.9;tickAll(.03);const u=G.near&&G.near[0];inp.use=true;tickAll(.03);for(let i=0;i<20;i++)tickAll(.05);const sv=mirT.sm();return [u,m[7].cov,m[7].cT,sv.cov.join('')]"""))
        print('puzzle',await J('',"""G.rk='wait';G.rc=99;P.x=I_().proj[0]+1;P.y=I_().proj[1];tickAll(.03);const a=G.near&&G.near[0];inp.use=true;tickAll(.03);const out=[a,G.proj];const W=[3,1,1];B().stds.forEach((s,i)=>{let n=0;P.x=s.x+.1;P.y=s.y-1;while(s.k!==W[i]&&n<200){n++;P.x=s.x+.1;P.y=s.y-1;if(!s.b)inp.use=true;tickAll(.05);G.rk='wait';G.rc=99}out.push(s.k+':'+n)});for(let i=0;i<60;i++)tickAll(.05);return out.concat([G.lit,G.md,G.cp,G.mdT.toFixed(1),room(1.5,12)>.5])"""))
        print('watched stays / unwatched comes',await J('',"""G.md=false;G.mdT=0;G.cp=0;const m=B().mirs[9];m.cov=0;G.rk='in';G.rm=m;G.rme=.4;G.rd=3;P.x=m.x+m.nx*3;P.y=m.y+m.ny*3;P.yaw=Math.atan2(-m.ny,-m.nx);P.pitch=0;draw(.01);for(let i=0;i<60;i++)tickAll(.05);const a=G.rme;P.yaw+=Math.PI;for(let i=0;i<60;i++)tickAll(.05);return [a.toFixed(2),G.rme.toFixed(2),G.rk]"""))
        print('all covered',await J('',"""G.rk='wait';B().mirs.forEach(m=>{if(!m.cov)mirT.cover(m)});return [G.rk]"""))
        print('freeze / move',await J('',"""const t=(mv)=>{start();G.md=true;G.mdT=1;G.enT=1;G.bk=2;G.sT=1.6;G.bt=99;P.y=22;P.x=1.5;let n=0;while(G.bk===2&&!G.over&&n<400){n++;inp.my=mv;tickAll(.03)}inp.my=0;return [G.over>0,G.who,n]};return [t(0),t(.6)]"""))
        print('hit twice',await J('',"""start();G.md=true;G.mdT=1;G.enT=1;G.bk=1;G.bt=99;const L=[];let n=0,h=0;while(!G.over&&n<900){n++;const a=2;P.x=1.5+Math.cos(a)*5.9;P.y=31+Math.sin(a)*5.9;P.vx=P.vy=0;tickAll(.03);if(G.hurt>0&&!h){h=1;L.push('hurt@'+n)}}L.push('dead@'+n,G.who);start();G.md=true;G.mdT=1;G.enT=1;G.bk=1;G.bt=99;n=0;P.cr=true;while(!G.over&&n<900){n++;P.x=1.5+Math.cos(2)*5.9;P.y=31+Math.sin(2)*5.9;tickAll(.03)}L.push('ducking over='+!!G.over);return L"""))
        for e in (1,2,3):
            print('ending',e,await J('',f"""mirT.clearMir();start();G.cp=2;G.fin=1;G.bk=9;G.sh=0;G.bn=3;G.notes=['watch','phone','shoe'];const I=I_(),q=[0,I.door,I.sit,I.bro][{e}];P.x=q[0]-({e}==3?.2:-.15);P.y=q[1]-.9;G.enT=1;tickAll(.03);const u=G.near&&G.near[0];inp.use=true;tickAll(.03);let n=0;while(G.mode==='play'&&n<400){{n++;tickAll(.05)}}return [u,G.end,G.mode,document.querySelector('#w-h').textContent,S.ends.join()]"""))
        await J('',"""start();G.cp=1;G.notes=['cleaner','watch'];G.time=77;G.rk='wait';for(const m of [0,3])mirT.cover(B().mirs[m]);return 0""");await go(4)
        print('continue',await J('',"""const l=document.querySelector('#pl').textContent;start();return [l,G.cp,G.notes.join(),P.y.toFixed(1),G.md,B().mirs.filter(m=>m.cov).length]"""))
        await J('',"screen_('title');return 0");await g.evaluate("document.querySelector('[data-a=chapters]').click()");await g.evaluate("draw(.05)");await g.screenshot(path='mi/s_chap.png')
        await g.evaluate("screen_('title');S.seen=[1,2,4,5,7,8,9,10,18,21];document.querySelector('[data-a=archive]').click()");await g.screenshot(path='mi/s_arch.png')
        await go(3);print('part one ends ->',await J('',"start();G.intro=0;G.win=1;G.over=.001;for(let i=0;i<150;i++)tickAll(.05);return [G.mode,document.querySelector('#nx').textContent,document.querySelector('#w-h').textContent]"))
        await g.evaluate("document.querySelector('#nx').click()");await g.wait_for_timeout(1500);print(await g.evaluate("JSON.parse(localStorage.tent).ch"))
        for ch in(0,1,2):
            await go(ch);print('older',ch,await J('',"start();for(let i=0;i<120;i++){inp.my=1;P.yaw+=.02;tickAll(.05)}inp.my=0;draw(.05);return [G.mode,document.body.className]"))
        await b.close()
asyncio.run(main())
