import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        c=await b.new_context(viewport=dict(width=844,height=390));g=await c.new_page();g.on('pageerror',lambda e:print('ERR',str(e)[:500]))
        async def go(ch):
            await g.goto(f'http://localhost:8123/?test&touch&ch={ch}');await g.wait_for_function("document.body.dataset.s=='title'",timeout=120000);await g.evaluate("G.hands=1;0")
        J=lambda js:g.evaluate("()=>{"+js+"}")
        await go(5)
        H="window.use=(re)=>{tickAll(.02);const n=G.near&&G.near[0];if(!n||!re.test(n))return 'NO:'+n;inp.use=true;tickAll(.02);return n};window.away=()=>{B().pup.x=20;B().pup.y=-9;G.ps=0;G.pw=[20,-9];B().mars.forEach(m=>{if(!m.fr){m.x=21;m.y=-9;m.hold=0}})};"
        print('talk',await J(H+"asyT.clearAsy();start();away();const I=I_();P.x=I.jug[0]+1.4;P.y=I.jug[1]-1;const a=use(/TALK/);return [a,G.sci,G.cuts,G.cp]"))
        print('parts',await J("const I=I_(),o=[];for(const q of I.parts){away();G.jt=0;P.x=q[0];P.y=q[1]-1.0;if(room(P.x,P.y)<.3){P.y=q[1]+1}o.push(use(/TAKE THE/))}return o.concat(G.parts)"))
        print('thread: still/duck/step/cut',await J("""const I=I_();const T=I.thr,out=[];const at=(i,cr,run)=>{away();G.tch={};G.shk={};G.ps=0;const t=T[i];P.x=(t[0]+t[2])/2;P.y=(t[1]+t[3])/2;P.cr=cr;P.eye=cr?.92:1.6;tickAll(.02);return !!G.tch[i]};
 const hi=T.findIndex(t=>t[4]===0&&t[5]>1.2),mid=T.findIndex(t=>t[4]===0&&t[5]<1),mv=T.findIndex(t=>t[4]===1);out.push('high standing '+at(hi,false),'high ducking '+at(hi,true),'middle ducking '+at(mid,true));let lo=0,top=0;for(let k=0;k<70;k++){G.time=100+k*.1;const h=asyT.thH(mv);if(h<.1&&!lo){lo=1;out.push('low '+at(mv,false))}if(h>1.9&&!top){top=1;out.push('raised '+at(mv,false))}}
 G.tch={};P.cr=false;away();const t=T[mid];P.x=(t[0]+t[2])/2;P.y=(t[1]+t[3])/2+(t[1]===t[3]?.7:0);if(t[0]===t[2])P.x+=.7;P.yaw=t[1]===t[3]?-1.57:3.14;const n0=G.cuts;out.push(use(/CUT THE/),n0+'>'+G.cuts,'after cut '+at(mid,false));return out"""))
        print('ball+free',await J("away();const I=I_();P.x=I.balls[1][0];P.y=I.balls[1][1];const a=use(/BALL/);G.jt=0;P.x=I.jug[0]+1.4;P.y=I.jug[1]-1;const b=use(/GIVE/);const m=B().mars[0];m.x=0;m.y=-9;P.x=1.2;P.y=-9;const c=use(/FREE/);return [a,b,G.cuts,c,G.freed.join()]"))
        print('box',await J("away();G.jt=0;const I=I_();P.x=I.tab[0]-1;P.y=I.tab[1]-.6;const a=use(/PUT/);for(let i=0;i<220;i++)tickAll(.05);return [a,G.put,G.td,G.cp,G.tdT,room(1,7)>.3,B().pup.x,B().pup.y]"))
        print('still vs move near her',await J("""const f=(mv)=>{start();G.s1=1;const q=B().pup;P.x=-14;P.y=-9.2;q.x=-13.0;q.y=-9.2;G.ps=0;G.pw=[-20,-9];let n=0;while(!G.over&&n<160){n++;inp.my=mv;tickAll(.05)}inp.my=0;const r=!!G.over;G.over=0;return r};asyT.clearAsy();return ['still caught '+f(0),'moving caught '+f(1)]"""))
        for e in(1,2,3):
            print('ending',e,await J(f"""asyT.clearAsy();start();G.sci=true;G.cuts=9;G.td=true;G.tdT=1;G.cp=2;G.freed={'[1,1,1]' if e==3 else '[0,0,0]'};const I=I_();G.rn=4;G.ro=[3,3,3,3,2,0];G.s4=1;G.mb=9;P.x=0;P.y=I.win[4][1]-1.1;B().pup.x=0;B().pup.y=13;P.x=.5;const a=use(/ROPE/);for(let i=0;i<70;i++)tickAll(.05);const f=G.f;P.x=0;P.y={'I.exit[1]' if e==1 else 'G.f2[1]-.6'};const u=use({'/WALK/' if e==1 else '/OWN/'});let n=0;while(G.mode==='play'&&n<300){{n++;tickAll(.05)}}return [a,f,u,G.end,G.mode,document.querySelector('#w-h').textContent]"""))
        await J("asyT.clearAsy();start();G.sci=true;G.cuts=3;G.parts=['drum','comb'];G.cp=1;away();const I=I_();P.x=I.balls[0][0];P.y=I.balls[0][1];use(/BALL/);return 0");await go(5)
        print('continue',await J("const l=document.querySelector('#pl').textContent;start();return [l,G.cp,G.parts.join(),G.cuts,G.blN.join(''),P.x,P.y]"))
        await g.evaluate("screen_('title');document.querySelector('[data-a=chapters]').click()");await g.evaluate("draw(.05)");await g.screenshot(path='as/s_chap.png')
        await go(4);print('part two ends ->',await J("mirT.clearMir();start();G.cp=2;G.fin=1;mirT.ending(1);for(let i=0;i<170;i++)tickAll(.05);return [G.mode,document.querySelector('#nx').textContent]"))
        for ch in(0,1,2,3,4):
            await go(ch);print('older',ch,await J("start();for(let i=0;i<120;i++){inp.my=1;P.yaw+=.02;tickAll(.05)}inp.my=0;draw(.05);return G.mode"))
        await b.close()
asyncio.run(main())
